const form=document.getElementById('converter');
const fileInput=document.getElementById('media');
const fileTitle=document.getElementById('file-title');
const fileSubtitle=document.getElementById('file-subtitle');
const dropzone=document.getElementById('dropzone');
const cols=document.getElementById('cols');
const strength=document.getElementById('strength');
const progress=document.getElementById('progress');
const errorBox=document.getElementById('error');
const success=document.getElementById('success');
const submit=document.getElementById('submit');
let resultUrl=null;

cols.addEventListener('input',()=>document.getElementById('cols-value').textContent=cols.value+' символів');
strength.addEventListener('input',()=>document.getElementById('strength-value').textContent=strength.value+'%');
fileInput.addEventListener('change',()=>{
  const file=fileInput.files[0];
  if(!file)return;
  fileTitle.textContent=file.name;
  fileSubtitle.textContent=(file.size/1024/1024).toFixed(1)+' МБ · готовий до обробки';
  dropzone.classList.add('drag');
});
['dragenter','dragover'].forEach(name=>dropzone.addEventListener(name,e=>{e.preventDefault();dropzone.classList.add('drag')}));
['dragleave','drop'].forEach(name=>dropzone.addEventListener(name,e=>{e.preventDefault();if(name==='drop'&&e.dataTransfer.files.length){fileInput.files=e.dataTransfer.files;fileInput.dispatchEvent(new Event('change'))}else dropzone.classList.remove('drag')}));

form.addEventListener('submit',async e=>{
  e.preventDefault();
  errorBox.classList.add('hidden');success.classList.add('hidden');
  if(!fileInput.files.length){showError('Спочатку вибери файл.');return}
  if(resultUrl){URL.revokeObjectURL(resultUrl);resultUrl=null}
  const data=new FormData(form);
  data.set('strength',(Number(strength.value)/100).toString());
  submit.disabled=true;progress.classList.remove('hidden');
  try{
    const response=await fetch('/convert',{method:'POST',body:data});
    if(!response.ok){
      let message='Не вдалося обробити файл.';
      try{const payload=await response.json();message=payload.error||message}catch{}
      throw new Error(message);
    }
    const blob=await response.blob();
    if(!blob.size)throw new Error('Сервер повернув порожній файл.');
    resultUrl=URL.createObjectURL(blob);
    document.getElementById('result-preview').src=resultUrl;
    document.getElementById('download').href=resultUrl;
    success.classList.remove('hidden');
    success.scrollIntoView({behavior:'smooth',block:'start'});
  }catch(err){showError(err.message||'Помилка з’єднання із сервером. Спробуй ще раз.')}
  finally{progress.classList.add('hidden');submit.disabled=false}
});
function showError(message){errorBox.textContent=message;errorBox.classList.remove('hidden');errorBox.scrollIntoView({behavior:'smooth',block:'center'})}
window.addEventListener('beforeunload',()=>{if(resultUrl)URL.revokeObjectURL(resultUrl)});
