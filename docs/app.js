import {firebaseConfig,vapidPublicKey} from "./firebase-config.js";
import {initializeApp} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-app.js";
import {getAuth,signInAnonymously} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js";
import {getFirestore,doc,setDoc,serverTimestamp} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js";
import {getMessaging,getToken,isSupported} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-messaging.js";
const button=document.getElementById("enable"),status=document.getElementById("status");
button.addEventListener("click",async()=>{
 try{
  if(firebaseConfig.apiKey==="REPLACE_ME"||!vapidPublicKey.startsWith("B"))throw Error("Add Firebase web config and VAPID public key first.");
  if(!("Notification"in window)||!("serviceWorker"in navigator))throw Error("Use a supported browser such as Chrome on Android.");
  if(await Notification.requestPermission()!=="granted")throw Error("Notification permission was not granted.");
  const app=initializeApp(firebaseConfig),auth=getAuth(app),user=(await signInAnonymously(auth)).user;
  if(!(await isSupported()))throw Error("Firebase Messaging is not supported in this browser.");
await navigator.serviceWorker.register("./firebase-messaging-sw.js");

const registration = await navigator.serviceWorker.ready;

if (!registration.active) {
  throw new Error("Service Worker is not active. Please reload and try again.");
}

const token = await getToken(getMessaging(app), {
  vapidKey: vapidPublicKey,
  serviceWorkerRegistration: registration
});
  if(!token)throw Error("Could not obtain an FCM token.");
  const id=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(token)).then(b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,"0")).join(""));
  await setDoc(doc(getFirestore(app),"pushTokens",id),{token,uid:user.uid,platform:"web",updatedAt:serverTimestamp()});
  status.textContent="Notifications registered on this device.";
 }catch(e){status.textContent=e.message||String(e);}
});
