export type Category = 'internet'|'speed'|'wifi'|'device'|'websites'|'other';
export const categories: {id:Category; title:string; subtitle:string; keywords:RegExp}[] = [
 {id:'internet',title:'No internet',subtitle:'Connected, but nothing loads',keywords:/no internet|internet.*not working|offline|no connection|can't access internet|connected.*(nothing loads|no access|not loading)|connects?.*but.*(nothing loads|no internet|not working|can't load)/i},
 {id:'speed',title:'Slow connection',subtitle:'Lag, buffering or slow downloads',keywords:/slow|lag|buffer|speed|latency/i},
 {id:'wifi',title:'Wi-Fi won’t connect',subtitle:'Network or sign-in problems',keywords:/wi.?fi|wireless|ssid|authentication/i},
 {id:'device',title:'One device has a problem',subtitle:'Laptop, phone or other devices',keywords:/device|laptop|phone|computer/i},
 {id:'websites',title:'Websites won’t load',subtitle:'Some sites work, others fail',keywords:/website|dns|domain|browser|site/i},
 {id:'other',title:'Something else',subtitle:'Tell us what is happening',keywords:/$a/},
];
export const identify = (s:string):Category => categories.find(c=>c.keywords.test(s))?.id ?? 'other';
export const questions = [
 {key:'scope',text:'Is the problem affecting other devices too?',options:[['one','Only this device'],['all','Several devices'],['unknown','Not sure']]},
 {key:'connection',text:'Does your device show that it is connected to the network?',options:[['yes','Yes, connected'],['no','No, disconnected'],['unknown','Not sure']]},
 {key:'restart',text:'Have you tried reconnecting or restarting your device?',options:[['yes','Yes, still happening'],['no','Not yet'],['unknown','Not sure']]}
];
type Guide = {title:string;explanation:string;steps:string[];next:string};
export function guide(category:Category, answers:Record<string,string>):Guide {
 const base = {title:'More information is needed',explanation:'Several different problems can cause these symptoms. Start with basic connection checks.',steps:['Check whether Wi-Fi or Ethernet is connected.','Try opening another website or app.','Check whether another device on the same network works.'],next:'If it continues, ask your network administrator or internet provider for help.'};
 if(answers.connection==='no'||category==='wifi') return {title:'Possible Wi-Fi connection issue',explanation:'Your device may be unable to join or stay connected to the local network.',steps:['Confirm airplane mode is off and Wi-Fi is enabled.','Move closer to the router and select your usual network.','Reconnect using your existing credentials on your device. Do not share them here.','Check if another device can join the same network.'],next:'If several devices cannot connect, contact the router owner or administrator.'};
 if(category==='speed') return {title:'Possible weak signal or network congestion',explanation:'Slow speeds can come from signal quality, shared traffic, or your internet provider.',steps:['Move nearer the router or try Ethernet if available.','Pause large downloads or streaming on your own device.','Compare speed on another device at the same location.','If permitted, restart your own router after warning other users.'],next:'If speeds remain low on multiple devices, contact your provider.'};
 if(category==='websites') return {title:'Possible website or name-resolution issue',explanation:'A website may be unavailable, or your device may have trouble finding its address.',steps:['Try a different trusted website.','Try the same website on another device.','Reconnect to the known network and restart your browser.','Check the site’s status from a working connection.'],next:'If many sites fail while other apps work, ask a technician to check DNS.'};
 if(answers.scope==='all') return {title:'Possible shared network or provider issue',explanation:'When several devices have trouble, the router or internet connection is worth checking.',steps:['Check the router’s connection indicators.','Ask whether the provider has reported an outage.','Check that network cables are seated if you own the equipment.','Restart your own router only if authorized and safe for everyone using it.'],next:'Contact your internet provider if all devices remain offline.'};
 if(answers.scope==='one'||category==='device') return {title:'Possible device connection issue',explanation:'Other devices working suggests this device’s connection needs attention.',steps:['Toggle Wi-Fi off and on or reconnect your Ethernet cable.','Reconnect to the network you normally use.','Restart the affected device if you have not already done so.','Try a trusted alternative network to narrow down the cause.'],next:'If only your device continues to fail, contact device or network support.'};
 return base;
}
