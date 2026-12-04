import unreal as u
from pathlib import Path
out=Path(u.Paths.project_dir())/'Outputs/DetectiveOfficeIntegration'
out.mkdir(parents=True,exist_ok=True)
import json
r=u.AssetRegistryHelpers.get_asset_registry()
opts=u.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True)
roots=['/Game/Multimodal/02_Blueprints/Characters/Player/DetectiveOffice','/Game/Multimodal/02_Blueprints/Framework/DetectiveOffice','/Game/Multimodal/02_Blueprints/World/DetectiveOffice','/Game/Multimodal/90_Sandbox/Maps/DetectiveOffice']
a=[]
for root in roots:
 for d in r.get_assets_by_path(root,True):
  p=str(d.package_name)
  a.append({'asset':p,'class':str(d.asset_class_path.asset_name),'dependencies':[str(x) for x in r.get_dependencies(p,opts)]})
(out/'organization_audit.json').write_text(json.dumps(a,indent=2))
violations=[]
for row in a:
 if '/90_Sandbox/' not in row['asset']:
  violations.extend({'asset':row['asset'],'sandbox_dependency':p} for p in row['dependencies'] if '/90_Sandbox/' in p)
 for p in row['dependencies']:
  if p.startswith('/Game/') and not r.get_assets_by_package_name(p):
   violations.append({'asset':row['asset'],'missing_dependency':p})
blueprints=[]
for row in a:
 if row['class']=='Blueprint':
  bp=u.load_asset(row['asset'])
  status=str(bp.get_editor_property('status')) if bp else 'LOAD_FAILED'
  blueprints.append({'asset':row['asset'],'status':status})
  if not bp or bp.get_editor_property('status')!=u.BlueprintStatus.BS_UP_TO_DATE:
   violations.append({'asset':row['asset'],'status':status})
(out/'organization_validation.json').write_text(json.dumps({'assets':len(a),'blueprints':blueprints,'violations':violations},indent=2))
assert not violations,violations
