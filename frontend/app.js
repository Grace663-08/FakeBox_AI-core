const $ = (id) => document.getElementById(id);
const input = $('file'); const zone = $('dropzone'); let selected;
const size = (n) => n < 1024 * 1024 ? `${(n / 1024).toFixed(1)} KB` : `${(n / 1024 / 1024).toFixed(1)} MB`;
function showFile(file) { if (!file) return; selected = file; $('chosen').textContent = `${file.name} · ${file.type || 'unknown format'} · ${size(file.size)}`; }
input.addEventListener('change', () => showFile(input.files[0]));
zone.addEventListener('click', () => input.click());
['dragenter','dragover'].forEach(type => zone.addEventListener(type, event => { event.preventDefault(); zone.classList.add('active'); }));
['dragleave','drop'].forEach(type => zone.addEventListener(type, event => { event.preventDefault(); zone.classList.remove('active'); }));
zone.addEventListener('drop', event => showFile(event.dataTransfer.files[0]));
$('checker').addEventListener('submit', async event => { event.preventDefault(); const file = selected || input.files[0]; if (!file) return; const button = $('check'); button.disabled = true; button.textContent = 'Checking locally…';
  try { const body = new FormData(); body.append('file', file); const response = await fetch('/api/check', {method:'POST', body}); const data = await response.json(); if (!response.ok) throw Error(data.detail || 'The check failed.'); render(data); }
  catch (error) { alert(error.message); } finally { button.disabled = false; button.textContent = 'Check this file'; }
});
function render(data) { const r = data.result; const labels = {LIKELY_AI_GENERATED:'Likely AI-generated',LIKELY_HUMAN_CREATED:'Likely human-created',UNCERTAIN:'Uncertain'}; $('verdict').textContent = labels[r.verdict] || 'Uncertain'; $('verdict').className = r.verdict === 'LIKELY_AI_GENERATED' ? 'ai' : r.verdict === 'LIKELY_HUMAN_CREATED' ? 'human' : 'uncertain'; $('bar').style.width = `${r.ai_probability}%`; $('bar').className = $('verdict').className; $('score').textContent = `${r.ai_probability}% AI-generation signal`; $('scope').textContent = r.scope; $('model').textContent = `Model: ${r.model}`; $('filedetails').textContent = `${data.file.media_type} · ${size(data.file.size_bytes)}`; $('explanation').textContent = data.explanation.text; $('explanationMeta').textContent = data.explanation.status === 'AVAILABLE' ? `Generated locally with ${data.explanation.model}` : `Ollama unavailable: ${data.explanation.detail || 'no connection details'}`; $('result').classList.remove('hidden'); $('result').scrollIntoView({behavior:'smooth',block:'center'}); }

