"""Fit the shared ClientHome HUD to its 16:9 camera frame through editor MCP."""
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def rpc(method, params, session=None):
    headers = {'Content-Type': 'application/json',
               'Accept': 'application/json, text/event-stream'}
    if session:
        headers['Mcp-Session-Id'] = session
    request = urllib.request.Request(
        'http://127.0.0.1:8000/mcp',
        json.dumps(dict(jsonrpc='2.0', id=1, method=method, params=params)).encode(),
        headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read().decode()
        if raw.startswith(('event:', 'data:')):
            raw = next(line[6:] for line in raw.splitlines() if line.startswith('data: '))
        return json.loads(raw), response.headers.get('Mcp-Session-Id')


def call(name, arguments):
    _, session = rpc('initialize', dict(protocolVersion='2024-11-05', capabilities={},
                                      clientInfo=dict(name='ClientHomeUILayout', version='1')))
    return rpc('tools/call', dict(name=name, arguments=arguments), session)[0]

UMG = 'UMGToolSet.UMGToolSet'
OBJECT = 'editor_toolset.toolsets.object.ObjectTools'
APP = 'EditorToolset.EditorAppToolset'
ASSET = '/Game/Multimodal/04_UI/Widgets/ClientHome/WBP_CH_Popup'
BP = {'refPath': ASSET + '.WBP_CH_Popup'}


def tool(toolset, name, **arguments):
    response = call('call_tool', dict(toolset_name=toolset, tool_name=name,
                                    arguments=arguments))
    result = response['result']
    if result.get('isError'):
        raise RuntimeError(result)
    value = json.loads(result['content'][0]['text'])
    return value.get('returnValue', value)


def props(instance, **values):
    assert tool(OBJECT, 'set_properties', instance=instance,
                values=json.dumps(values)), values


def main():
    if tool(APP, 'IsPIERunning'):
        tool(APP, 'StopPIE')
    tree = tool(UMG, 'GetWidgets', widgetBlueprint=BP)
    widgets = tree['widgets']
    if any(w['widgetClassPath']['refPath'] == '/Script/UMG.ScaleBox' for w in widgets):
        raise RuntimeError('Existing ScaleBox found; inspect before changing layout again.')
    root = next(w for w in widgets if w['widgetName'] == 'PopupRoot')['widget']
    root_info = next(w for w in widgets if w['widget'] == root)
    box = next((w for w in widgets if w['widget'] == root_info['parent']
                and w['widgetClassPath']['refPath'] == '/Script/UMG.SizeBox'), None)
    if box is None:
        box = tool(UMG, 'WrapWidgets', widgetBlueprint=BP, widgets=[root],
                   wrapperClass={'refPath': '/Script/UMG.SizeBox'})[0]
    print('SizeBox:', json.dumps(box))
    props(box['widget'], WidthOverride=1920, HeightOverride=1080,
          bOverride_WidthOverride=True, bOverride_HeightOverride=True,
          Visibility='HitTestInvisible')
    scale = tool(UMG, 'WrapWidgets', widgetBlueprint=BP, widgets=[box['widget']],
                 wrapperClass={'refPath': '/Script/UMG.ScaleBox'})[0]
    print('ScaleBox:', json.dumps(scale))
    props(scale['widget'], Stretch='ScaleToFit', StretchDirection='Both',
          Visibility='HitTestInvisible')
    tree = tool(UMG, 'GetWidgets', widgetBlueprint=BP)
    for w in tree['widgets']:
        if w['widget'] == box['widget']:
            props(w['slot'], HorizontalAlignment='HAlign_Center',
                  VerticalAlignment='VAlign_Center')
    print('Compile:', tool(UMG, 'CompileWidgetBlueprint', widgetBlueprint=BP))
    saved = tool('editor_toolset.toolsets.asset.AssetTools', 'save_assets',
                 asset_paths=[ASSET])
    if not saved:
        raise RuntimeError('Save failed. Close standalone game instances and retry saving in the editor.')
    print('Save:', saved)
    report = tool(UMG, 'GetWidgetDescription', widgetBlueprint=BP)
    (ROOT / 'Outputs/ClientHomeLinear/ui_frame_after.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
