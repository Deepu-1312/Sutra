import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { jsPDF } from 'jspdf';
import api from '../services/api';

interface AskSutraProps {
  onRoute: (route: string) => void;
}

interface Message {
  sender: 'user' | 'sutra';
  text: string;
  timestamp: Date;
  method?: string;
  evidence?: string;
  action_route?: string;
  confidence?: number;
}

const CANNED_QUERIES = [
  { text: "Show me chain-snatching hotspots in Bengaluru South this month", label: "🗺️ Hotspots" },
  { text: "Who connects these three FIRs?", label: "🕸️ Offender Link" },
  { text: "ಈ ಪ್ರದೇಶದಲ್ಲಿ ಅಪರಾಧ ಏಕೆ ಹೆಚ್ಚಿದೆ?", label: "🌳 CPTED (ಕನ್ನಡ)" },
  { text: "Which offenders should we prioritize?", label: "⚖️ Priority List" }
];

const AskSutra: React.FC<AskSutraProps> = ({ onRoute }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      sender: 'sutra',
      text: "Hello! I am SUTRA, your crime intelligence assistant. Ask me about hotspots, networks, forecasts, or offender risks.",
      timestamp: new Date()
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [speechLang, setSpeechLang] = useState<'en-IN' | 'kn-IN'>('en-IN');
  const [loading, setLoading] = useState(false);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const recognitionRef = useRef<any>(null);

  // Auto Scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isOpen]);

  // Web Speech ASR Setup
  useEffect(() => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (SpeechRecognition) {
      const rec = new SpeechRecognition();
      rec.continuous = false;
      rec.interimResults = false;
      
      rec.onstart = () => {
        setIsListening(true);
      };
      
      rec.onresult = (event: any) => {
        const text = event.results[0][0].transcript;
        if (text) {
          setInputValue(text);
        }
      };
      
      rec.onerror = (err: any) => {
        console.error("Speech Recognition Error:", err);
        setIsListening(false);
      };
      
      rec.onend = () => {
        setIsListening(false);
      };
      
      recognitionRef.current = rec;
    }
  }, []);

  const toggleListen = () => {
    if (!recognitionRef.current) {
      alert("Speech recognition is not supported in this browser. Please use Chrome or Edge.");
      return;
    }
    
    if (isListening) {
      recognitionRef.current.stop();
    } else {
      recognitionRef.current.lang = speechLang;
      recognitionRef.current.start();
    }
  };

  const handleSend = async (textToSend: string) => {
    const query = textToSend.trim();
    if (!query) return;

    // Add user message
    const userMsg: Message = {
      sender: 'user',
      text: query,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMsg]);
    setInputValue('');
    setLoading(true);

    try {
      const res = await api.post('/chat/ask', null, { params: { query } });
      const envelope = res.data;
      const resultData = envelope.result || {};
      
      const sutraMsg: Message = {
        sender: 'sutra',
        text: resultData.response || "No response received.",
        timestamp: new Date(),
        method: envelope.method,
        evidence: envelope.evidence,
        action_route: resultData.action_route,
        confidence: envelope.confidence
      };

      setMessages(prev => [...prev, sutraMsg]);

      // Auto routing trigger
      if (resultData.action_route) {
        setTimeout(() => {
          onRoute(resultData.action_route);
        }, 1200);
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        sender: 'sutra',
        text: "Error contacting SUTRA service. Please verify server connectivity.",
        timestamp: new Date()
      }]);
    } finally {
      setLoading(false);
    }
  };

  // Text to Speech
  const speakMessage = (text: string) => {
    if (!window.speechSynthesis) return;
    window.speechSynthesis.cancel(); // Stop any ongoing speech
    
    const utterance = new SpeechSynthesisUtterance(text);
    // Auto-detect language
    const isKannada = /[\u0C80-\u0CFF]/.test(text);
    utterance.lang = isKannada ? 'kn-IN' : 'en-IN';
    window.speechSynthesis.speak(utterance);
  };

  // jsPDF Chat Export
  const exportPDF = () => {
    const doc = new jsPDF();
    
    // Title Banner
    doc.setFillColor(26, 27, 46); // Dark primary
    doc.rect(0, 0, 210, 40, 'F');
    
    doc.setTextColor(255, 255, 255);
    doc.setFont("helvetica", "bold");
    doc.setFontSize(22);
    doc.text("SUTRA CHAT REPORT", 20, 26);
    
    doc.setFontSize(10);
    doc.setFont("helvetica", "normal");
    doc.text("Karnataka State Police · SCRB Intelligence Platform", 120, 26);
    
    let y = 55;
    
    messages.forEach((msg, idx) => {
      if (y > 270) {
        doc.addPage();
        y = 20;
      }
      
      // Timestamp
      doc.setFontSize(8);
      doc.setTextColor(150, 150, 150);
      doc.text(msg.timestamp.toLocaleString(), 20, y);
      y += 5;
      
      // Sender Header
      doc.setFontSize(10);
      if (msg.sender === 'user') {
        doc.setTextColor(26, 27, 46);
        doc.setFont("helvetica", "bold");
        doc.text("QUESTION / USER:", 20, y);
      } else {
        doc.setTextColor(92, 124, 250); // Indigo
        doc.setFont("helvetica", "bold");
        doc.text("ANSWER / SUTRA:", 20, y);
      }
      y += 5;

      // Text block with auto wrapping
      doc.setFont("helvetica", "normal");
      doc.setTextColor(50, 50, 50);
      const splitText = doc.splitTextToSize(msg.text, 170);
      doc.text(splitText, 20, y);
      y += (splitText.length * 5) + 3;

      // Evidence Trail (for SUTRA)
      if (msg.sender === 'sutra' && msg.evidence) {
        doc.setFillColor(245, 245, 247);
        const evText = `Method: ${msg.method || 'N/A'}\nEvidence Trail: ${msg.evidence}`;
        const splitEv = doc.splitTextToSize(evText, 160);
        
        doc.rect(20, y, 170, (splitEv.length * 4) + 6, 'F');
        doc.setFontSize(8);
        doc.setTextColor(80, 80, 80);
        doc.text(splitEv, 25, y + 5);
        y += (splitEv.length * 4) + 12;
      }
      
      y += 5; // spacing between entries
    });

    doc.save(`SUTRA-Query-Report-${Date.now()}.pdf`);
  };

  return (
    <>
      {/* Floating Toggle Button */}
      <button
        id="sutra-chat-toggle"
        onClick={() => setIsOpen(!isOpen)}
        className="fixed bottom-6 right-6 w-14 h-14 bg-gradient-to-tr from-sutra-700 to-sutra-500 text-white rounded-full flex items-center justify-center shadow-xl hover:scale-105 active:scale-95 transition-all duration-300 z-50 group border border-white/10"
      >
        <span className="relative flex h-3 w-3 absolute top-0 right-0">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-sutra-300 opacity-75"></span>
          <span className="relative inline-flex rounded-full h-3 w-3 bg-sutra-400"></span>
        </span>
        <span className="text-2xl group-hover:rotate-12 transition-transform duration-300">💬</span>
      </button>

      {/* Floating Chat Panel */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 50, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 50, scale: 0.95 }}
            className="fixed bottom-24 right-6 w-96 h-[500px] glass-card flex flex-col shadow-2xl z-50 border border-white/10 overflow-hidden"
          >
            {/* Header */}
            <div className="p-4 bg-surface-900/80 border-b border-surface-850 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="text-xl">🤖</span>
                <div>
                  <h3 className="text-xs font-black tracking-wider text-sutra-300 uppercase">Ask SUTRA</h3>
                  <p className="text-[10px] text-gray-500">Conversational AI Assistant</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={exportPDF}
                  title="Export chat log to PDF"
                  className="p-1.5 rounded bg-surface-800 hover:bg-surface-750 text-xs text-gray-400 hover:text-white transition"
                >
                  📄 Export
                </button>
                <button
                  onClick={() => setIsOpen(false)}
                  className="text-xs text-gray-500 hover:text-white transition p-1"
                >
                  ✕
                </button>
              </div>
            </div>

            {/* Message Area */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-surface-950/20">
              {messages.map((msg, index) => (
                <div
                  key={index}
                  className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}
                >
                  <div
                    className={`max-w-[85%] p-3 rounded-xl text-xs leading-relaxed ${
                      msg.sender === 'user'
                        ? 'bg-sutra-700/30 text-sutra-100 border border-sutra-600/30 rounded-tr-none'
                        : 'bg-surface-900/80 text-gray-200 border border-surface-800 rounded-tl-none'
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{msg.text}</p>
                    
                    {msg.sender === 'sutra' && (
                      <div className="flex items-center justify-between mt-2 pt-2 border-t border-surface-850/60 text-[9px] text-gray-400">
                        <button
                          onClick={() => speakMessage(msg.text)}
                          className="hover:text-sutra-300 flex items-center gap-1 transition"
                        >
                          🔊 Read Aloud
                        </button>
                        {msg.confidence !== undefined && (
                          <span>Confidence: {(msg.confidence * 100).toFixed(0)}%</span>
                        )}
                      </div>
                    )}
                  </div>

                  {/* Evidence & Action indicators */}
                  {msg.sender === 'sutra' && msg.evidence && (
                    <div className="mt-1 max-w-[85%] bg-surface-950/80 p-2 rounded-lg border border-surface-850 text-[9px] text-gray-500 space-y-1">
                      <div>
                        <strong className="text-gray-400">Method:</strong> {msg.method}
                      </div>
                      <div>
                        <strong className="text-gray-400">Evidence Trail:</strong> {msg.evidence}
                      </div>
                      {msg.action_route && (
                        <div className="text-sutra-300 font-extrabold flex items-center gap-1 mt-1">
                          <span>➡️ Auto-Routing to:</span>
                          <span className="capitalize">{msg.action_route} View</span>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
              {loading && (
                <div className="flex items-center gap-2 text-xs text-gray-500 py-1">
                  <span className="animate-bounce">●</span>
                  <span className="animate-bounce delay-100">●</span>
                  <span className="animate-bounce delay-200">●</span>
                  <span>SUTRA is thinking...</span>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Quick Chips */}
            <div className="p-2 border-t border-surface-850 bg-surface-950/40 overflow-x-auto flex gap-1.5 scrollbar-thin">
              {CANNED_QUERIES.map((q, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSend(q.text)}
                  className="px-2.5 py-1 bg-surface-900 border border-surface-800 rounded-full text-[10px] text-gray-400 hover:text-white hover:border-sutra-600 transition whitespace-nowrap"
                >
                  {q.label}
                </button>
              ))}
            </div>

            {/* Input Form */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSend(inputValue);
              }}
              className="p-3 bg-surface-900/90 border-t border-surface-850 flex items-center gap-2"
            >
              {/* Voice toggle */}
              <button
                type="button"
                onClick={toggleListen}
                className={`p-2 rounded-lg border transition flex items-center justify-center ${
                  isListening 
                    ? 'bg-red-500/20 text-red-400 border-red-500/40 animate-pulse'
                    : 'bg-surface-800 hover:bg-surface-750 text-gray-400 border-surface-800'
                }`}
                title="Voice Input (ASR)"
              >
                🎙️
              </button>

              {/* Language selection for Speech */}
              <select
                value={speechLang}
                onChange={(e: any) => setSpeechLang(e.target.value)}
                className="bg-surface-800 text-[10px] text-gray-400 border border-surface-800 rounded px-1 py-1 focus:outline-none focus:border-sutra-600"
                title="ASR Language"
              >
                <option value="en-IN">EN</option>
                <option value="kn-IN">KN</option>
              </select>

              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder={isListening ? "Listening..." : "Ask SUTRA (EN / ಕನ್ನಡ)..."}
                className="flex-1 px-3 py-1.5 bg-surface-950 border border-surface-800 rounded-lg text-xs text-gray-300 focus:outline-none focus:border-sutra-600"
              />

              <button
                type="submit"
                disabled={!inputValue.trim() || loading}
                className="px-3 py-1.5 bg-sutra-700/50 hover:bg-sutra-600/70 disabled:bg-surface-800 disabled:text-gray-600 text-white rounded-lg text-xs font-semibold transition"
              >
                Send
              </button>
            </form>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};

export default AskSutra;
