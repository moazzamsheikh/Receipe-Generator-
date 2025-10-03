const ingredientsEl = document.getElementById('ingredients');
const cuisineEl = document.getElementById('cuisine');
const previewEl = document.getElementById('preview');
const generateBtn = document.getElementById('generate');
const clearBtn = document.getElementById('clear');
const resultEl = document.getElementById('result');

function renderPreview(){
  const ingredients = ingredientsEl.value.trim();
  const cuisine = cuisineEl.value.trim() || 'Any';
  if(!ingredients){
    previewEl.textContent = 'No input yet — enter ingredients to see the prompt preview.';
    return;
  }
  previewEl.textContent = `Ingredients: ${ingredients}\nCuisine: ${cuisine}\n\nPlease produce a short recipe name, estimated time, and step-by-step procedure.`
}

ingredientsEl.addEventListener('input', renderPreview);
cuisineEl.addEventListener('input', renderPreview);

clearBtn.addEventListener('click', ()=>{
  ingredientsEl.value=''; cuisineEl.value=''; renderPreview(); resultEl.className='result empty'; resultEl.textContent='No result yet';
});

async function generate(){
  const raw = ingredientsEl.value.trim();
  if(!raw){
    alert('Please enter at least one ingredient');
    return;
  }
  const list = raw.split(',').map(s=>s.trim()).filter(Boolean);
  const cuisine = cuisineEl.value.trim() || '';

  generateBtn.disabled = true; generateBtn.textContent='Generating...';
  resultEl.className='result'; resultEl.innerHTML = '<em>Waiting for response…</em>';

  try{
    const resp = await fetch('/get_receipe/', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ list_of_ingredients: list, cuisine })
    });

    if(!resp.ok){
      const err = await resp.text();
      resultEl.innerHTML = `<div class="error">Error: ${resp.status} - ${err}</div>`;
      return;
    }

    const data = await resp.json();

    resultEl.innerHTML = `
      <div class="title">${escapeHtml(data.recipe)}</div>
      <div class="meta">Time: ${escapeHtml(data.time)}</div>
      <div class="procedure">${escapeHtml(data.procedure)}</div>
    `;
  }catch(err){
    resultEl.innerHTML = `<div class="error">${escapeHtml(String(err))}</div>`;
  }finally{
    generateBtn.disabled = false; generateBtn.textContent='Generate Recipe';
  }
}

generateBtn.addEventListener('click', generate);

function escapeHtml(s){
  return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;').replace(/'/g,'&#39;');
}

// initial render
renderPreview();
