const film = document.querySelector('#film')
const song = new Audio()
const caption = document.querySelector('#line')
const info = document.querySelector('#status')
let lyrics = []
function sync() {
  if (!song.src || !song.readyState) return
  song.playbackRate = film.playbackRate
  if (film.currentTime >= song.duration) return song.pause()
  if (Math.abs(song.currentTime - film.currentTime) > .09) song.currentTime = film.currentTime
  if (!film.paused && !film.seeking && song.paused)
    song.play().catch(() => { info.textContent = '请暂停再播放 / Pause and resume' })
}
for (const event of ['playing','seeked','ratechange']) film.addEventListener(event,sync)
for (const event of ['pause','waiting','seeking','ended']) film.addEventListener(event,()=>song.pause())
film.ontimeupdate = () => {
  const t = film.currentTime
  caption.textContent = t < 291.82 ? lyrics.findLast(row=>row.time<=t)?.text || '' : ''
  caption.style.top = t>=149 && t<160 ? '6%' : 'auto'
  caption.style.bottom = t>=149 && t<160 ? 'auto' : '9%'
  if (film.readyState >= 3) sync()
}
document.querySelector('#track').onchange = e => {
  const file = e.target.files[0]
  if (!file) return
  film.pause()
  if(song.src) URL.revokeObjectURL(song.src)
  song.src = URL.createObjectURL(file)
  song.onloadedmetadata = sync
  info.textContent = file.name + ' · 点击播放 / Press play'
}
document.querySelector('#words').onchange = async e => {
  const file = e.target.files[0]
  if (!file) return
  lyrics = (await file.text()).split(/\r?\n/).flatMap(row => {
    const tag = /\[(\d+):(\d+(?:\.\d+)?)\]/g
    return Array.from(row.matchAll(tag),m=>({time:Number(m[1])*60+Number(m[2]),text:row.replace(tag,'').trim()}))
  }).sort((a,b)=>a.time-b.time)
  info.textContent = file.name + ' · ' + lyrics.length + ' cues'
  film.ontimeupdate()
}
for(const [time,name] of [[0,'上弦'],[11.78,'苏醒'],[50.57,'胸针'],[68.13,'心跳'],[137.15,'早餐'],[149,'红线'],[176,'寻找'],[220.53,'四问'],[266.13,'尾奏'],[292,'记录']]){
  const button = document.createElement('button')
  button.textContent = name
  button.onclick = () => { film.currentTime=time }
  document.querySelector('#nav').append(button)
}
