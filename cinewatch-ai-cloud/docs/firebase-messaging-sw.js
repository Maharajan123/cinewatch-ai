importScripts("https://www.gstatic.com/firebasejs/10.14.1/firebase-app-compat.js");
importScripts("https://www.gstatic.com/firebasejs/10.14.1/firebase-messaging-compat.js");
firebase.initializeApp({apiKey: "AIzaSyCfkxvyfx8WTKvkwzAmEPyKkj6NgvmOHqA",
  authDomain: "cinewatch-ai.firebaseapp.com",
  projectId: "cinewatch-ai",
  storageBucket: "cinewatch-ai.firebasestorage.app",
  messagingSenderId: "11375820092",
  appId: "1:11375820092:web:2ecc0fc84bfe2da28af239"});
const messaging=firebase.messaging();
messaging.onBackgroundMessage(payload=>self.registration.showNotification(payload.notification?.title||"CineWatch AI",{body:payload.notification?.body||"Booking update",icon:"./icon-192.png",data:{url:payload.data?.url||"./"}}));
self.addEventListener("notificationclick",event=>{event.notification.close();event.waitUntil(clients.openWindow(event.notification.data?.url||"./"));});
