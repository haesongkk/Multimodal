from editor_toolset.toolsets.blueprint import BlueprintTools as B
E=u.get_editor_subsystem(u.EditorAssetSubsystem)
mp=u.load_asset('/Game/ExternalAssets/DetectiveOffice/movie/MP_Video')
mp.set_editor_property('loop',True)
E.save_loaded_asset(mp,False)
base='/Game/Multimodal/02_Blueprints/World/DetectiveOffice'
p=base+'/BP_DetectiveOfficeMonitorAudio'
bp=u.load_asset(p) if E.does_asset_exist(p) else B.create(base,'BP_DetectiveOfficeMonitorAudio',u.Actor.static_class())
s=u.get_engine_subsystem(u.SubobjectDataSubsystem)
hs=s.k2_gather_subobject_data_for_blueprint(bp)
def obj(h):return u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
h=next((h for h in hs if isinstance(obj(h),u.MediaSoundComponent)),None)
if h is None:h,r=s.add_new_subobject(u.AddNewSubobjectParams(parent_handle=hs[0],new_class=u.MediaSoundComponent.static_class(),blueprint_context=bp))
sound=obj(h)
sound.set_editor_property('media_player',mp)
sound.set_editor_property('auto_activate',True)
B.compile_blueprint(bp)
E.save_loaded_asset(bp,False)
asub=u.get_editor_subsystem(u.EditorActorSubsystem)
if not any(a.get_actor_label()=='DetectiveOfficeMonitorAudio' for a in asub.get_all_level_actors()):
 a=asub.spawn_actor_from_class(E.load_blueprint_class(p),u.Vector(1250,480,150))
 a.set_actor_label('DetectiveOfficeMonitorAudio')
u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
(out/'audio_setup.txt').write_text(str(bp.get_editor_property('status')))
