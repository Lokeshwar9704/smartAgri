import React, { useState, useEffect, useRef } from 'react';
import api from '../services/api';
import { Bot, User, Send, RefreshCw, Sparkles, AlertCircle } from 'lucide-react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

const Assistant: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [chatLoading, setChatLoading] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const fetchHistory = async () => {
    try {
      const res = await api.get('/api/assistant/history');
      setMessages(res.data.messages || []);
    } catch (err) {
      console.error('Failed to load chat logs:', err);
    } finally {
      setChatLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (textToSend?: string) => {
    const messageText = textToSend || input;
    if (!messageText.trim()) return;

    if (!textToSend) setInput('');
    setLoading(true);

    const tempUserMsg: Message = {
      role: 'user',
      content: messageText,
      timestamp: new Date().toISOString()
    };
    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const res = await api.post('/api/assistant/chat', {
        message: messageText
      });
      
      const tempBotMsg: Message = {
        role: 'assistant',
        content: res.data.response,
        timestamp: new Date().toISOString()
      };
      setMessages((prev) => [...prev, tempBotMsg]);
    } catch (err) {
      console.error('Chat request failed:', err);
      const tempErrorMsg: Message = {
        role: 'assistant',
        content: '⚠️ Failed to connect to AI assistant. Please verify uvicorn gateway connection.',
        timestamp: new Date().toISOString()
      };
      setMessages((prev) => [...prev, tempErrorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const quickPrompts = [
    "Audit my soil diagnostics report",
    "Remedy tomato leaf late blight disease",
    "Explain smart irrigation moisture limits",
    "Suggest crop NPK fertilizer correctives"
  ];

  return (
    <div className="h-[calc(100vh-80px)] flex flex-col justify-between max-w-4xl mx-auto glass-panel rounded-2xl border border-white/5 overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-white/5 bg-slate-900/50 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-agri-green/20 to-agri-accent/20 flex items-center justify-center border border-agri-green/30 text-agri-green shadow-md">
            <Bot size={22} />
          </div>
          <div>
            <h2 className="text-sm font-bold text-white leading-tight">AI Farming Assistant</h2>
            <p className="text-[10px] text-slate-400 mt-0.5">LangChain context-aware agronomy specialist</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Ollama Status</span>
          <span className="w-2.5 h-2.5 rounded-full status-online" />
        </div>
      </div>

      {/* Message Stream */}
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
        {chatLoading ? (
          <div className="h-full w-full flex items-center justify-center">
            <div className="w-8 h-8 border-4 border-agri-green border-t-transparent rounded-full animate-spin" />
          </div>
        ) : messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto space-y-4">
            <div className="w-16 h-16 rounded-full bg-white/5 border border-white/10 flex items-center justify-center text-slate-400">
              <Sparkles size={28} />
            </div>
            <div>
              <h3 className="text-white font-bold">Start Agronomic Consultation</h3>
              <p className="text-xs text-slate-400 mt-1">Ask questions about NPK values, irrigation schedules, or crop diagnostic procedures.</p>
            </div>

            {/* Quick Actions */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2 w-full pt-4">
              {quickPrompts.map((prompt, i) => (
                <button
                  key={i}
                  onClick={() => handleSend(prompt)}
                  className="px-4 py-2.5 rounded-xl bg-slate-900/60 hover:bg-agri-green/10 border border-white/5 text-left text-xs text-slate-300 transition duration-300 hover:text-white hover:border-agri-green/30 truncate"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map((msg, i) => {
              const isBot = msg.role === 'assistant';
              return (
                <div key={i} className={`flex ${isBot ? 'justify-start' : 'justify-end'} items-start space-x-3`}>
                  {isBot && (
                    <div className="w-8 h-8 rounded-lg bg-slate-900 border border-white/10 flex items-center justify-center text-agri-green flex-shrink-0">
                      <Bot size={16} />
                    </div>
                  )}
                  <div className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed border ${
                    isBot 
                      ? 'bg-slate-900/50 border-white/5 text-slate-200 rounded-tl-none font-sans' 
                      : 'bg-gradient-to-r from-agri-green/10 to-teal-500/10 border-agri-green/20 text-white rounded-tr-none'
                  }`}>
                    {/* Render message content preserving linebreaks */}
                    <div className="whitespace-pre-line select-text">
                      {msg.content}
                    </div>
                    <span className="block text-[9px] text-slate-500 text-right mt-1.5 font-mono">
                      {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                  {!isBot && (
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-agri-green to-agri-accent flex items-center justify-center text-white flex-shrink-0 text-xs font-bold shadow-sm">
                      U
                    </div>
                  )}
                </div>
              );
            })}
            {loading && (
              <div className="flex justify-start items-start space-x-3">
                <div className="w-8 h-8 rounded-lg bg-slate-900 border border-white/10 flex items-center justify-center text-agri-green flex-shrink-0">
                  <Bot size={16} />
                </div>
                <div className="rounded-2xl px-4 py-3 bg-slate-900/50 border border-white/5 text-slate-400 text-sm rounded-tl-none flex items-center space-x-2">
                  <RefreshCw className="animate-spin" size={14} />
                  <span>Synthesizing answer...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Input Form */}
      <div className="p-4 border-t border-white/5 bg-slate-900/30">
        <form 
          onSubmit={(e) => { e.preventDefault(); handleSend(); }}
          className="flex space-x-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading || chatLoading}
            className="flex-1 px-4 py-3 glass-input text-sm"
            placeholder="Type your agronomy question..."
          />
          <button
            type="submit"
            disabled={loading || chatLoading || !input.trim()}
            className="p-3 bg-gradient-to-r from-agri-green to-teal-500 hover:from-teal-400 hover:to-agri-green rounded-xl text-slate-950 font-bold transition duration-300 disabled:opacity-50"
          >
            <Send size={18} />
          </button>
        </form>
      </div>
    </div>
  );
};

export default Assistant;
