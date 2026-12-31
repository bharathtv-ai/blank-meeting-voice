// This copy sends no usage numbers. The page calls track.send(name, details) at every step (a reply, a word looked up, a meeting finished),
// so you can connect your own service here.
const track={send(name,details){},watch(busy,where){},level(v){},active:()=>0,asked:true,off:true,toggle(){return true}};
