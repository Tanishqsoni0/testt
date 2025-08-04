import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";
import {getFirestore} from "firebase/firestore";


const firebaseConfig = {
  apiKey: import.meta.env.VITE_API_KEY,
  authDomain: "ai-teacher-6410e.firebaseapp.com",
  projectId: "ai-teacher-6410e",
  storageBucket: "ai-teacher-6410e.firebasestorage.app",
  messagingSenderId: "333517798346",
  appId: "1:333517798346:web:e23808d9e24519fc66ed33",
  measurementId: "G-WH2RYVETCG"
};

const app = initializeApp(firebaseConfig);

export const auth = getAuth()
export const db = getFirestore()