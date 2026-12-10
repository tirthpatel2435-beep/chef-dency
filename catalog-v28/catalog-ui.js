let recipePage=0,recipeSearchTimer=null;
function catalogThumb(r){
 if(FOOD_ASSETS.has(r.id))return '<span class="catalog-thumb"><img src="food-images/'+E(r.id)+'.webp" alt="'+E(r.name[S.lang])+'" loading="lazy" decoding="async" width="52" height="52"></span>';
 return '<span class="catalog-thumb catalog-placeholder" aria-label="'+tr('No dish photo available','વાનગીનો ફોટો ઉપલબ્ધ નથી')+'">'+symbol(r)+'</span>';
}
function catalogRow(r,compact=false){
 return '<button type="button" class="catalog-result'+(compact?' compact':'')+'" data-act="recipe:'+E(r.id)+'">'+catalogThumb(r)+'<span class="catalog-label"><strong>'+E(r.name[S.lang]||r.name.en)+'</strong><small>'+E(r.name[S.lang==='gu'?'en':'gu'])+'</small><small class="catalog-type">'+(r.approved_menu?tr('Approved recipe','મંજૂર વાનગી'):tr('Recipe variation · draft','વાનગીનો પ્રકાર · ડ્રાફ્ટ'))+'</small></span><span class="catalog-arrow" aria-hidden="true">›</span></button>';
}
function catalogResults(){
 const r=RecipeCatalog.page(query,filter==='approved',recipePage,40);
 recipePage=r.page;
 const first=r.total?r.page*r.size+1:0,last=Math.min(r.total,(r.page+1)*r.size);
 return '<div class="catalog-summary"><strong>'+E(r.total.toLocaleString(S.lang==='gu'?'gu-IN':'en-IN'))+' '+tr('recipes','વાનગીઓ')+'</strong><small>'+first+'–'+last+' / '+r.total+'</small></div>'+
 (r.items.length?'<div class="catalog-results">'+r.items.map(x=>catalogRow(x)).join('')+'</div>':'<div class="card catalog-empty"><h3>'+tr('No matching recipes','વાનગી મળી નથી')+'</h3><p class="muted">'+tr('Try an ingredient, a shorter name or another spelling.','સામગ્રી, ટૂંકું નામ અથવા બીજી જોડણી અજમાવો.')+'</p>'+btn(tr('Clear search','શોધ સાફ કરો'),'catalog-clear','secondary')+'</div>')+
 (r.pages>1?'<div class="catalog-pages"><button type="button" data-act="catalog-page:-1" '+(r.page===0?'disabled':'')+' aria-label="Previous page">‹</button><span>'+tr('Page','પાનું')+' '+(r.page+1)+' / '+r.pages+'</span><button type="button" data-act="catalog-page:1" '+(r.page===r.pages-1?'disabled':'')+' aria-label="Next page">›</button></div>':'');
}
function catalogSuggestions(){
 if(!RecipeCatalog.norm(query))return '';
 const result=RecipeCatalog.search(query,filter==='approved');
 const correction=result.correction?'<button type="button" class="catalog-correction" data-act="catalog-correct">'+tr('Did you mean:','શું તમે આ શોધવા માંગો છો:')+' <strong>'+E(result.correction)+'</strong>?</button>':'';
 if(!result.total)return correction;
 return correction+'<div class="catalog-suggest-title">'+tr('Quick matches','ઝડપી મેળ')+'</div><div class="catalog-suggestions">'+result.items.slice(0,5).map(r=>catalogRow(r,true)).join('')+'</div>';
}
function updateCatalog(){
 if(screen!=='recipes')return;
 const result=$('catalog-results'),suggest=$('catalog-suggest');
 if(result)result.innerHTML=catalogResults();
 if(suggest)suggest.innerHTML=catalogSuggestions();
}
function recipes(){
 return '<div class="catalog-screen"><div class="catalog-heading"><span class="eyebrow">CHEF DENCY · RECIPE LIBRARY</span><h1>'+tr('Recipes','વાનગીઓ')+'</h1><p class="muted">'+tr('Browse every recipe, ingredient and variation.','દરેક વાનગી, સામગ્રી અને પ્રકાર શોધો.')+'</p></div><div class="catalog-tabs"><button type="button" data-act="filter:approved" aria-pressed="'+(filter==='approved')+'">'+tr('Approved','મંજૂર')+' <small>34</small></button><button type="button" data-act="filter:all" aria-pressed="'+(filter==='all')+'">'+tr('All knowledge','બધી વાનગીઓ')+' <small>'+Knowledge.size+'</small></button></div>'+
 '<form id="searchform" class="catalog-search" role="search"><label for="recipe-search" class="tirth-sr">'+tr('Search recipes','વાનગી શોધો')+'</label><span aria-hidden="true">⌕</span><input id="recipe-search" type="search" name="q" autocomplete="off" maxlength="100" placeholder="'+tr('Type a dish or ingredient…','વાનગી અથવા સામગ્રી લખો…')+'" value="'+E(query)+'"><button type="button" class="catalog-clear" data-act="catalog-clear" aria-label="'+tr('Clear search','શોધ સાફ કરો')+'">×</button><button type="submit">'+tr('Search','શોધો')+'</button></form>'+
 '<p class="catalog-hint">'+tr('Live suggestions · Gujarati, English & Roman Gujarati · typo correction','લાઇવ સૂચનો · ગુજરાતી, અંગ્રેજી અને રોમન ગુજરાતી · જોડણી સુધારણા')+'</p><div id="catalog-suggest" aria-live="polite">'+catalogSuggestions()+'</div>'+
 (filter==='all'?'<p class="catalog-note">'+tr('Includes 34 approved recipes and 5,768 generated draft variations. Only the approved dishes have image assets; other entries show category icons.','34 મંજૂર વાનગીઓ અને 5,768 બનાવેલા ડ્રાફ્ટ પ્રકાર. મંજૂર વાનગીઓની છબીઓ છે; બાકી માટે શ્રેણીના ચિહ્નો છે.')+'</p>':'')+
 '<div id="catalog-results">'+catalogResults()+'</div></div>';
}
