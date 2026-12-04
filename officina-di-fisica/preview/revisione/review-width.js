// Review-only layout fixture. The app, Core and controls remain the same.
// It tests a CSS column width; it does not pretend to emulate a device.
const width=Number(new URLSearchParams(location.search).get('larghezza'));
if([320,390,768,1200].includes(width)){
  document.documentElement.dataset.reviewWidth=String(width);
  document.documentElement.style.width=`${width}px`;
  document.documentElement.style.setProperty('--review-width',`${width}px`);
  const notice=document.createElement('p');
  notice.className='review-width-notice';
  notice.textContent=`Prova di disposizione · ${width} px CSS · `;
  const back=document.createElement('a');back.href='./review.html';back.textContent='Cambia larghezza';notice.append(back);
  document.body.prepend(notice);
}
