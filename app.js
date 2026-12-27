const $ = id => document.getElementById(id);
async function loadPosts(){
  const q = $('search').value;
  const r = await fetch('/api/posts?q='+encodeURIComponent(q));
  const posts = await r.json();
  $('posts').innerHTML = posts.length ? posts.map(p => `
    <article class="post"><h3>${esc(p.title)}</h3>
    <div class="meta">r/${esc(p.subreddit)} · u/${esc(p.author||'deleted')} · ${new Date(p.created_utc*1000).toLocaleString()} · ▲ ${p.score}</div>
    ${p.selftext ? `<p>${esc(p.selftext.slice(0,5000))}</p>` : ''}
    ${p.media_url ? `<img loading="lazy" src="${p.media_url}" alt="Gespeichertes Medium">` : ''}
    <p><a href="${esc(p.permalink)}" target="_blank" rel="noreferrer">Originalbeitrag öffnen ↗</a></p></article>`).join('') : '<p class="empty">Keine archivierten Beiträge gefunden.</p>';
}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
$('go').addEventListener('click', async()=>{
  $('go').disabled=true; $('status').textContent='Prüfe Subreddit und starte Abruf…';
  try{
    const r=await fetch('/api/archive',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({subreddit:$('sub').value,limit:Number($('limit').value)})});
    const data=await r.json(); if(!r.ok) throw new Error(data.detail||'Abruf fehlgeschlagen');
    $('status').textContent=`Fertig: ${data.checked} Beiträge aus r/${data.subreddit} geprüft.`;
    await loadPosts();
  }catch(e){$('status').textContent='Fehler: '+e.message;}
  finally{$('go').disabled=false;}
});
$('search').addEventListener('input',loadPosts);
loadPosts();
