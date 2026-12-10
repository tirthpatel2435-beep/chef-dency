#!/usr/bin/env python3
"""Install exactly the 34 approved food assets; no changes to recipes, AI or menus."""
import pathlib, sys, json, zipfile, shutil
root=pathlib.Path(sys.argv[1])
pack=pathlib.Path(sys.argv[2])
web=root/'web'
recipes=json.loads((web/'data/approved_recipes.json').read_text())
expected={r['id']:r['name'] for r in recipes}
assert set(expected)=={f'M{i:02}' for i in range(1,35)}
out=web/'food-images'; out.mkdir(exist_ok=True)
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None, 'Bad zip checksum'
    manifest=json.loads(z.read('food-images/manifest.json'))
    assert set(manifest)==set(expected),'Recipe IDs do not match approved dishes'
    allowed={'generated-food-image','illustration'}
    for rid,v in manifest.items():
        assert v['file']==rid+'.webp' and v['name']==expected[rid] and v['type'] in allowed
        b=z.read('food-images/'+v['file'])
        assert 100<len(b)<500000 and b[:4]==b'RIFF' and b[8:12]==b'WEBP'
        (out/v['file']).write_bytes(b)
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
def replace(s,a,b):
    if a not in s:raise RuntimeError('Missing integration anchor: '+a[:120])
    return s.replace(a,b,1)
p=web/'app.js';s=p.read_text()
helper="""const FOOD_ASSETS = new Set(["M01","M02","M03","M04","M05","M06","M07","M08","M09","M10","M11","M12","M13","M14","M15","M16","M17","M18","M19","M20","M21","M22","M23","M24","M25","M26","M27","M28","M29","M30","M31","M32","M33","M34"]);
const FOOD_ILLUSTRATIONS = new Set(['M10','M11','M12','M13','M14','M15','M16','M17','M18','M19','M20','M23','M33','M34']);
function foodImage(r,detail=false){
 if(!r||!FOOD_ASSETS.has(r.id))return detail?'<span style="font-size:45px">'+symbol(r)+'</span>':'<span class="symbol" aria-hidden="true">'+symbol(r)+'</span>';
 const alt=E(r.name[S.lang]||r.name.en),label=FOOD_ILLUSTRATIONS.has(r.id)?tr('Food illustration','વાનગીનું ચિત્ર'):tr('AI food image','AI વાનગી છબી');
 return '<span class="'+(detail?'food-hero-wrap':'food-thumb-wrap')+'"><img class="'+(detail?'food-hero':'food-thumb')+'" src="food-images/'+r.id+'.webp" alt="'+alt+'" width="'+(detail?320:72)+'" height="'+(detail?320:72)+'" loading="lazy" decoding="async">'+(detail?'<small class="food-image-credit">'+E(label)+'</small>':'')+'</span>';
}
"""
# Build deterministic identifier and type lists from verified manifest.
helper=helper
s=replace(s,'function dish(id){',helper+'function dish(id){')
s=replace(s,'<span class="symbol" aria-hidden="true">'+chr(36)+'{symbol(r)}</span><div><strong>',chr(36)+'{foodImage(r)}<div><strong>')
s=replace(s,'<span style="font-size:45px">'+chr(36)+'{symbol(r)}</span><h1>',chr(36)+'{foodImage(r,true)}<h1>')
p.write_text(s)
p=web/'style.css';s=p.read_text()
s+='\n.food-thumb-wrap{display:block;flex:0 0 64px;width:64px;height:64px}.food-thumb{display:block;width:64px;height:64px;object-fit:cover;border-radius:12px;border:1px solid #d8c69a}.food-hero-wrap{display:block;max-width:320px;margin:0 auto 12px;text-align:center}.food-hero{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:16px;border:1px solid #d8c69a}.food-image-credit{display:block;opacity:.8;font-size:11px;margin:5px 0}.dish{align-items:center;gap:10px}.dish>div{min-width:0;flex:1}.dish strong{overflow-wrap:anywhere}\n'
p.write_text(s)
p=web/'sw.js';s=p.read_text()
s=replace(s,"chef-dency-v2-hybrid-20261210","chef-dency-v21-food-20261210")
# Pre-cache 34 local images, so recipes can display offline.
s=replace(s,"const FILES=[","const FILES=["+','.join(json.dumps('food-images/'+rid+'.webp') for rid in sorted(expected))+",'food-images/manifest.json',")
p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text()
s=replace(s,"versionCode 3; versionName '2.0-dev'","versionCode 4; versionName '2.1-dev'");p.write_text(s)
p=root/'android/app/src/main/java/com/chefdency/app/MainActivity.java';s=p.read_text()
s=replace(s,'p.endsWith(".png")?"image/png"', 'p.endsWith(".webp")?"image/webp":p.endsWith(".png")?"image/png"')
s=replace(s,'type.equals("image/png")?null:"UTF-8"','type.startsWith("image/")?null:"UTF-8"');p.write_text(s)
print('Installed exactly 34 dish images:',sum(v['type']=='generated-food-image' for v in manifest.values()),'generated photo assets,',sum(v['type']=='illustration' for v in manifest.values()),'illustrations.')
