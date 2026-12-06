"""골목길(LV_Alley_Proto)에 고양이 발자국을 배치한다.

강의 '언리얼 파이썬 3'의 스태틱 메시 배치 예제를 확장했다.
- 스태틱 메시를 일정 간격(STEP)으로 배치한다.
- 모퉁이에서는 매 발자국마다 방향을 일정 각도씩 늘려 휘어지며 이어지게 한다.
- 왼발·오른발처럼 좌우로 번갈아 조금씩 비켜 놓는다.

실행: 에디터에서 LV_Alley_Proto를 연 뒤 콘솔에 `py place_cat_pawprints.py`
또는 Tools > Execute Python Script로 이 파일을 연다.
다시 실행하면 이전에 배치한 발자국(태그 Pawprint)을 지우고 새로 배치한다.
"""
import math

import unreal

MESH_PATH = "/Game/Multimodal/03_Graphics/Meshes/Props/SM_Prop_Pawprint_01.SM_Prop_Pawprint_01"
LABEL_PREFIX = "Clue_Pawprint_"
TAG = "Pawprint"
FOLDER = "CocoDetective/Alley_Proto/Gameplay/Pawprints"

STEP = 45.0          # 발자국 간격
SIDE_OFFSET = 7.0    # 좌우로 비켜 놓는 거리
Z = 0.5              # 바닥 위 높이
SCALE = unreal.Vector(0.96, 0.96, 1.6)
TURN_RADIUS = 150.0  # 모퉁이에서 휘어지는 반지름
CLUE_ID = "Alley_Pawprints"  # 근처 발자국을 하이라이트하는 단서
HIGHLIGHT_COUNT = 9

START = unreal.Vector(-244.0, -2447.0, Z)
START_HEADING = 180.0  # 도(degree). 180 = -X(서쪽)

# (명령, 값): forward = 직진 거리, turn = 회전 각도(+는 왼쪽, -는 오른쪽)
PATH = [
    ("forward", 3456.0),  # 큰길을 따라 갈림길 2까지
    ("turn", -90.0),      # 북쪽 골목으로 휘어 들어감
    ("forward", 600.0),
    ("turn", 90.0),       # 뒷골목 서쪽으로 휘어짐
    ("forward", 1330.0),  # 박스 더미 앞까지
]


def build_points():
    """거북이 그래픽처럼 경로를 따라 걸으며 (x, y, 진행 방향) 목록을 만든다."""
    points = []
    x, y, heading = START.x, START.y, START_HEADING
    for command, value in PATH:
        if command == "forward":
            for _ in range(int(value // STEP)):
                points.append((x, y, heading))
                x += math.cos(math.radians(heading)) * STEP
                y += math.sin(math.radians(heading)) * STEP
        elif command == "turn":
            arc = abs(math.radians(value)) * TURN_RADIUS
            count = max(1, int(round(arc / STEP)))
            delta = value / count  # 매 발자국마다 같은 각도만큼 방향을 바꾼다
            for _ in range(count):
                points.append((x, y, heading))
                heading += delta
                x += math.cos(math.radians(heading)) * STEP
                y += math.sin(math.radians(heading)) * STEP
    return points


def remove_old(actor_subsystem):
    removed = 0
    for actor in actor_subsystem.get_all_level_actors():
        if actor.actor_has_tag(TAG) or actor.get_actor_label().startswith(LABEL_PREFIX):
            actor_subsystem.destroy_actor(actor)
            removed += 1
    return removed


def main():
    mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
    if not mesh:
        unreal.log_error("발자국 메시를 불러올 수 없습니다: " + MESH_PATH)
        return

    actor_subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    points = build_points()
    with unreal.ScopedEditorTransaction("Place cat pawprints"):
        removed = remove_old(actor_subsystem)
        for index, (x, y, heading) in enumerate(points):
            side = SIDE_OFFSET if index % 2 == 0 else -SIDE_OFFSET
            normal = math.radians(heading + 90.0)
            location = unreal.Vector(x + math.cos(normal) * side, y + math.sin(normal) * side, Z)
            # 메시는 진행 방향보다 90도 작은 yaw가 정면이다(서쪽 이동 = yaw 90).
            rotation = unreal.Rotator(0.0, 0.0, heading - 90.0)
            actor = actor_subsystem.spawn_actor_from_object(mesh, location, rotation)
            actor.set_actor_scale3d(SCALE)
            actor.set_actor_label("%s%03d" % (LABEL_PREFIX, index + 1))
            actor.tags = [TAG]
            actor.set_folder_path(FOLDER)

        linked = link_clue_highlights(actor_subsystem)

    unreal.log("고양이 발자국 배치 완료: 기존 %d개 제거, 새로 %d개 배치, 단서 하이라이트 %d개 연결" % (removed, len(points), linked))


def link_clue_highlights(actor_subsystem):
    """발자국 단서(Alley_Pawprints)가 근처 발자국을 하이라이트하도록 다시 연결한다.

    발자국을 지우고 새로 만들면 단서의 HighlightTargets 참조가 비게 되므로 매번 다시 채운다.
    """
    actors = actor_subsystem.get_all_level_actors()
    paws = [a for a in actors if a.actor_has_tag(TAG)]
    for actor in actors:
        try:
            clue_id = actor.get_editor_property("ClueID")
        except Exception:
            continue
        if str(clue_id) != CLUE_ID:
            continue
        center = actor.get_actor_location()
        def distance(pawprint):
            location = pawprint.get_actor_location()
            return math.hypot(location.x - center.x, location.y - center.y)

        nearest = sorted(paws, key=distance)[:HIGHLIGHT_COUNT]
        actor.set_editor_property("HighlightTargets", nearest)
        return len(nearest)
    return 0


main()
