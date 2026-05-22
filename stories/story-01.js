StoryUtils.initMusic();
StoryUtils.initFinalMask();
const line='谢谢你愿意拆开。我想把以后写成很长很长的信，每一页都有你。';
const seal=document.getElementById('sealBtn');
const letter=document.getElementById('letter');
const typeLine=document.getElementById('typeLine');
let i=0;
seal.addEventListener('click',()=>{
  seal.classList.add('hidden');
  letter.classList.remove('hidden');
  const t=setInterval(()=>{
    typeLine.textContent+=line[i++];
    if(i>=line.length){clearInterval(t);setTimeout(()=>StoryUtils.showQuestion('questionBox'),800);}
  },45);
});
StoryUtils.onYes(()=>{
  StoryUtils.gatherHeart(['喜欢你','想见你','陪着你','偏爱你','慢慢爱','心给你','每一天','都是你'],()=>{
    document.getElementById('hintFinal').hidden=false;
    document.body.classList.add('ready-final');
  });
});
StoryUtils.initNoChase(document.getElementById('noBtn'),document.getElementById('result'));
