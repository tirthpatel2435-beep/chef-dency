
function settingsSyncInfo(){
 if(!S.connectionKey)return {tone:'muted',title:tr('Not linked · optional','જોડાણ નથી · વૈકલ્પિક'),detail:tr('Your data stays on this device. Link another device only if you want to share your meal plans and chat history.','તમારો ડેટા આ ડિવાઇસમાં રહે છે. મેનુ અને ચેટ શેર કરવા હોય ત્યારે જ બીજું ડિવાઇસ જોડો.')};
 if(navigator.onLine===false)return {tone:'warning',title:tr('Linked · offline','જોડાયેલ · ઑફલાઇન'),detail:tr('Sync resumes when internet is available.','ઇન્ટરનેટ મળતાં સિંક ફરી શરૂ થશે.')};
 if(syncing||syncStatus==='Syncing')return {tone:'muted',title:tr('Syncing…','સિંક થઈ રહ્યું છે…'),detail:tr('Checking your private connection.','ખાનગી જોડાણ તપાસી રહ્યું છે.')};
 if(syncStatus==='Synced')return {tone:'good',title:tr('Devices synced','ડિવાઇસ સિંક થયા'),detail:tr('Encrypted synchronization is active.','એન્ક્રિપ્ટેડ સિંક ચાલુ છે.')};
 if(syncStatus==='Offline / sync unavailable')return {tone:'warning',title:tr('Linked · sync unavailable','જોડાયેલ · સિંક ઉપલબ્ધ નથી'),detail:tr('Your local data is safe to use. Try sync again.','સ્થાનિક ડેટા વાપરી શકો છો. ફરી સિંક તપાસો.')};
 return {tone:'muted',title:tr('Linked · waiting to sync','જોડાયેલ · સિંકની રાહ'),detail:tr('Check synchronization when online.','ઑનલાઇન હોય ત્યારે સિંક તપાસો.')};
}
function updateSettingsSyncStatus(){
 const el=$('settings-sync-state');if(!el)return;const st=settingsSyncInfo();el.dataset.tone=st.tone;el.querySelector('strong').textContent=st.title;el.querySelector('p').textContent=st.detail;
}
function settings(){
 const st=settingsSyncInfo(),ai=Ravi.state();
 const ready=ai.ready&&navigator.onLine!==false;
 const aiText=ready?tr('RAVI online ready','RAVI ઑનલાઇન તૈયાર'):ai.configured?tr('RAVI saved · currently unavailable','RAVI સાચવેલ · હાલ ઉપલબ્ધ નથી'):tr('RAVI not configured','RAVI ગોઠવેલ નથી');
 const row=(label,control)=>'<div class="settings-field"><label>'+label+'</label>'+control+'</div>';
 const section=(title,sub,content)=>'<section class="card settings-card"><h2>'+title+'</h2><p class="settings-sub">'+sub+'</p>'+content+'</section>';
 return '<div class="settings-page"><div class="settings-heading"><span class="eyebrow">CHEF DENCY</span><h1>'+tr('Settings','સેટિંગ્સ')+'</h1><p class="muted">'+tr('Make Chef Dency yours.','Chef Dency ને તમારી રીતે ગોઠવો.')+'</p></div>'+
 section(tr('Preferences','પસંદગી'),tr('Language, appearance and servings','ભાષા, દેખાવ અને વ્યક્તિઓ'),
 row(tr('Language','ભાષા'),'<select id="language" aria-label="Language"><option value="gu" '+(S.lang==='gu'?'selected':'')+'>ગુજરાતી</option><option value="en" '+(S.lang==='en'?'selected':'')+'>English</option></select>')+
 row(tr('Theme','થીમ'),'<select id="theme-select" aria-label="Theme"><option value="light" '+(S.theme==='light'?'selected':'')+'>Royal Emerald · Light</option><option value="dark" '+(S.theme==='dark'?'selected':'')+'>Royal Emerald · Dark</option></select>')+
 '<div class="settings-field"><label>'+tr('Servings','વ્યક્તિઓ')+'</label><div class="settings-stepper">'+btn('−','servings:-1','secondary')+'<strong>'+S.servings+'</strong>'+btn('+','servings:1','secondary')+'</div></div>')+
 section(tr('AI assistants','AI સહાયક'),tr('Two modes. No model download.','બે મોડ. મોડેલ ડાઉનલોડ જરૂરી નથી.'),
 '<div class="settings-status" data-tone="good"><strong>TIRTH · '+tr('Offline available','ઑફલાઇન ઉપલબ્ધ')+'</strong><p>'+tr('Cooking, general knowledge and caring responses.','રસોઈ, સામાન્ય જ્ઞાન અને કાળજીભર્યા જવાબ.')+'</p></div><div class="settings-status" data-tone="'+(ready?'good':'muted')+'"><strong>'+E(aiText)+'</strong><p>'+tr('NVIDIA connection is separate from device sync.','NVIDIA જોડાણ ડિવાઇસ સિંકથી અલગ છે.')+'</p></div><div class="settings-actions">'+btn(tr('Open RAVI settings','RAVI સેટિંગ્સ ખોલો'),'settings-ai','secondary')+'</div>')+
 section(tr('Meal reminders','ભોજનની યાદ'),tr('Choose your daily reminder times','દરરોજ યાદ અપાવવાનો સમય પસંદ કરો'),
 row(tr('Lunch','બપોર'),'<input type="time" id="lunch-time" aria-label="Lunch reminder" value="'+E(S.lunchTime)+'">')+row(tr('Dinner','રાત'),'<input type="time" id="dinner-time" aria-label="Dinner reminder" value="'+E(S.dinnerTime)+'">')+
 '<label class="settings-check"><input type="checkbox" id="notify" '+(S.notify?'checked':'')+'>'+tr('Enable reminders','યાદ અપાવો')+'</label><p class="settings-sub">'+tr('Android needs notification permission. Website reminders work while open.','Android માટે નોટિફિકેશન પરવાનગી જરૂરી. વેબસાઇટ ખુલ્લી હોય ત્યારે યાદ અપાવે છે.')+'</p>')+
 section(tr('Privacy and security','ગોપનીયતા અને સુરક્ષા'),tr('Protect local app access with a PIN.','PIN વડે સ્થાનિક એપ સુરક્ષિત રાખો.'),'<div class="settings-actions two">'+btn(tr('Set / change PIN','PIN ગોઠવો'),'pin-set','secondary')+btn(tr('Remove PIN','PIN દૂર કરો'),'pin-remove','secondary')+'</div>')+
 section(tr('Device sync & backup','ડિવાઇસ સિંક અને બેકઅપ'),tr('Optional encrypted synchronization, not needed for RAVI.','વૈકલ્પિક એન્ક્રિપ્ટેડ સિંક. RAVI માટે જરૂરી નથી.'),
 '<div id="settings-sync-state" class="settings-status" data-tone="'+st.tone+'"><strong>'+E(st.title)+'</strong><p>'+E(st.detail)+'</p></div><div class="settings-actions">'+(window.CHEF_CLOUD_CONFIG?btn(S.connectionKey?tr('Link another device','બીજું ડિવાઇસ જોડો'):tr('Connect devices','ડિવાઇસ જોડો'),'connect','secondary'):'')+(S.connectionKey?btn(tr('Check sync','સિંક તપાસો'),'sync-check','secondary'):'')+'</div>')+
 section(tr('Tools and offline data','સાધનો અને ઑફલાઇન ડેટા'),tr('Manage your kitchen library','રસોઈની લાઇબ્રેરી ગોઠવો'),'<div class="settings-actions two">'+btn(tr('Cooking history','રસોઈ ઇતિહાસ'),'history','secondary')+btn(tr('Available ingredients','સામગ્રી'),'pantry','secondary')+btn(tr('Measurement converter','માપ રૂપાંતર'),'convert','secondary')+'</div><div class="settings-actions offline-actions">'+btn(tr('Prepare full offline recipe library','બધી વાનગીઓ ઑફલાઇન રાખો'),'cache-library','secondary')+btn(tr('Save general knowledge offline','સામાન્ય જ્ઞાન ઑફલાઇન રાખો'),'cache-general','secondary')+'</div>')+
 '<div class="settings-footer"><strong>Chef Dency V2.6</strong><p>TIRTH Offline · RAVI Online</p><small>34 approved dishes · No ads</small></div></div>';
}
