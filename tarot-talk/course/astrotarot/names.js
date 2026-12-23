const MAJ="The Fool|The Magician|The High Priestess|The Empress|The Emperor|The Hierophant|The Lovers|The Chariot|Strength|The Hermit|Wheel of Fortune|Justice|The Hanged Man|Death|Temperance|The Devil|The Tower|The Star|The Moon|The Sun|Judgement|The World".split("|");
const SU={W:"Wands",C:"Cups",S:"Swords",P:"Pentacles"},NU=" Ace Two Three Four Five Six Seven Eight Nine Ten".split(" "),CO={P:"Page",N:"Knight",Q:"Queen",K:"King"};
module.exports=c=>c[0]==="M"?MAJ[+c.slice(1)]:`${CO[c.slice(1)]||NU[+c.slice(1)]} of ${SU[c[0]]}`;
