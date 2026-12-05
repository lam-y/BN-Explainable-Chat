import { useEffect, useState } from "react";
import "./css/App.css";
import type { Language } from "./language";
import Form from "./Form";
import Chat from "./Chat";

type Message = {
  sender: "user" | "system";
  text: string;
};

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);

  const [language, setLanguage] = useState<Language>("en");
  useEffect(() => {
    document.documentElement.lang = language;
    document.documentElement.dir = language === "ar" ? "rtl" : "ltr";
  }, [language]);

  return (
    <div className="app-container">
      <div className="form-container">
        <select className="language-select" aria-label="Language / اللغة" value={language} onChange={(event) => setLanguage(event.target.value as Language)}>
          <option value="en">English</option>
          <option value="ar">العربية</option>
        </select>
        <Form language={language} setMessages={setMessages} />
      </div>  

       <div className="chat-container">
        <Chat language={language} messages={messages} setMessages={setMessages} />
      </div>    
    </div>
  );
}