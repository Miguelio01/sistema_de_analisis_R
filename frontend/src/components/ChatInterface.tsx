"use client"

import React, { useState, useEffect, useRef } from 'react'
import { Send, User, Zap, Trophy, History, LayoutDashboard, PlusCircle, MessageSquare, LogOut, Loader2, Trash2 } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { cn } from '@/lib/utils'

// Usamos solo el SVG que sabemos que funciona perfectamente
import rappiLogo from '@/assets/rappi-logo.svg'

interface Message {
  role: 'user' | 'assistant'
  content: string
  tokens?: any
  is_milestone?: boolean
}

interface Session {
  id: number
  summary: string
  created_at: string
}

interface UserProfile {
  id: number
  username: string
}

export default function ChatInterface() {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [isReporting, setIsReporting] = useState(false)
  const [report, setReport] = useState<any>(null)
  const [sessionId, setSessionId] = useState<number | null>(null)
  const [user, setUser] = useState<UserProfile | null>(null)
  const [sessions, setSessions] = useState<Session[]>([])
  const [showLoginModal, setShowLoginModal] = useState(false)
  const [loginUsername, setLoginUsername] = useState('')
  const [isLoggingIn, setIsLoggingIn] = useState(false)

  // Ref para el auto-scroll
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Calcular total de tokens de la sesión
  const totalTokens = messages.reduce((acc, msg) => acc + (msg.tokens || 0), 0)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  // Desplazar al final cada vez que cambien los mensajes o el estado de carga
  useEffect(() => {
    scrollToBottom()
  }, [messages, isLoading])

  useEffect(() => {
    const savedUser = localStorage.getItem('rappi_user')
    if (savedUser) {
      const parsedUser = JSON.parse(savedUser)
      setUser(parsedUser)
      loadSessions(parsedUser.id)
    } else {
      setShowLoginModal(true)
    }
  }, [])

  const loadSessions = async (userId: number) => {
    try {
      const response = await fetch(`http://localhost:8000/users/${userId}/sessions`)
      const data = await response.json()
      setSessions(data)
    } catch (error) {
      console.error('Error al cargar sesiones:', error)
    }
  }

  const loadSessionMessages = async (sid: number) => {
    setIsLoading(true)
    setSessionId(sid)
    try {
      const response = await fetch(`http://localhost:8000/sessions/${sid}/messages`)
      const data = await response.json()
      setMessages(data)
    } catch (error) {
      console.error('Error al cargar mensajes:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!loginUsername.trim()) return
    setIsLoggingIn(true)
    try {
      const response = await fetch('http://localhost:8000/users/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: loginUsername })
      })
      const data = await response.json()
      setUser(data)
      localStorage.setItem('rappi_user', JSON.stringify(data))
      setShowLoginModal(false)
      loadSessions(data.id)
    } catch (error) {
      console.error('Error en login:', error)
    } finally {
      setIsLoggingIn(false)
    }
  }

  const handleLogout = () => {
    setUser(null)
    setSessions([])
    setMessages([])
    setSessionId(null)
    localStorage.removeItem('rappi_user')
    setShowLoginModal(true)
  }

  const deleteSession = async (e: React.MouseEvent, sid: number) => {
    e.stopPropagation() 
    if (!confirm('¿Estás seguro de eliminar esta conversación?')) return

    try {
      await fetch(`http://localhost:8000/sessions/${sid}`, { method: 'DELETE' })
      setSessions(prev => prev.filter(s => s.id !== sid))
      if (sessionId === sid) {
        setMessages([])
        setSessionId(null)
      }
    } catch (error) {
      console.error('Error al eliminar sesión:', error)
    }
  }

  const createNewChat = () => {
    setMessages([])
    setSessionId(null)
  }

  const generateReport = async () => {
    setIsReporting(true)
    try {
      const response = await fetch('http://localhost:8000/report')
      const data = await response.json()
      setReport(data)
    } catch (error) {
      console.error('Error al generar reporte:', error)
    } finally {
      setIsReporting(false)
    }
  }

  const sendMessage = async () => {
    if (!input.trim() || isLoading || !user) return

    const userMsg: Message = { role: 'user', content: input }
    setMessages(prev => [...prev, userMsg])
    const currentInput = input
    setInput('')
    setIsLoading(true)

    try {
      const response = await fetch('http://localhost:8000/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          question: currentInput, 
          session_id: sessionId,
          user_id: user.id
        })
      })
      const data = await response.json()
      
      const assistantMsg: Message = { 
        role: 'assistant', 
        content: data.answer,
        tokens: data.meta?.tokens || 0,
        is_milestone: data.is_milestone
      }
      
      setMessages(prev => [...prev, assistantMsg])
      if (data.session_id) {
        setSessionId(data.session_id)
        loadSessions(user.id)
      }
    } catch (error) {
      console.error('Error:', error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="flex h-screen bg-[#F8FAFC]">
      {/* Login Modal */}
      <AnimatePresence>
        {showLoginModal && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-sm p-6"
          >
            <motion.div 
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              className="bg-white rounded-[2.5rem] p-10 shadow-2xl max-w-md w-full border border-slate-100"
            >
              <div className="flex flex-col items-center text-center mb-8">
                <div className="mb-8">
                  <img src={rappiLogo.src} alt="Rappi Logo" className="h-10 object-contain" />
                </div>
                <h2 className="text-2xl font-bold text-slate-800 tracking-tight">Intelligence Operations</h2>
                <p className="text-slate-500 mt-2 text-sm">Consola de Análisis Avanzado para Operaciones Rappi.</p>
              </div>

              <form onSubmit={handleLogin} className="space-y-6">
                <div>
                  <input
                    type="text"
                    value={loginUsername}
                    onChange={(e) => setLoginUsername(e.target.value)}
                    placeholder="Tu nombre o email corporativo"
                    className="w-full px-6 py-4 bg-slate-50 border border-slate-200 rounded-2xl focus:outline-none focus:ring-4 focus:ring-[#FF441F]/10 focus:border-[#FF441F] transition-all font-medium text-slate-800 placeholder:text-slate-400"
                    required
                  />
                </div>
                <button
                  type="submit"
                  disabled={isLoggingIn}
                  className="w-full py-4 bg-[#FF441F] hover:bg-[#e63d1c] text-white rounded-2xl font-bold shadow-xl shadow-orange-100 transition-all flex items-center justify-center gap-2"
                >
                  {isLoggingIn ? <Loader2 className="w-5 h-5 animate-spin" /> : "Acceder a la Consola"}
                </button>
              </form>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <aside className="w-80 bg-white border-r border-slate-200 flex flex-col p-6 gap-8 shadow-sm">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-1 bg-white border border-slate-100 rounded-xl shadow-sm overflow-hidden flex items-center justify-center w-10 h-10">
              <img src={rappiLogo.src} alt="Rappi Icon" className="w-8 h-8 object-contain scale-150" />
            </div>
            <h1 className="font-bold text-slate-800 tracking-tight text-lg">Rappi Intel</h1>
          </div>
          {user && (
            <button 
              onClick={handleLogout}
              className="p-2 text-slate-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
              title="Cerrar Sesión"
            >
              <LogOut className="w-4 h-4" />
            </button>
          )}
        </div>

        <div className="space-y-4">
          <button 
            onClick={createNewChat}
            className="w-full flex items-center justify-center gap-2 py-3.5 px-4 bg-white border border-slate-200 hover:border-[#FF441F] text-slate-700 hover:text-[#FF441F] rounded-2xl font-bold transition-all active:scale-95 group"
          >
            <PlusCircle className="w-4 h-4 group-hover:scale-110 transition-transform" />
            Nueva Conversación
          </button>

          <button 
            onClick={generateReport}
            disabled={isReporting}
            className="w-full flex items-center justify-center gap-2 py-3.5 px-4 bg-[#FF441F] hover:bg-[#e63d1c] text-white rounded-2xl font-bold shadow-xl shadow-orange-100 transition-all disabled:opacity-50 active:scale-95"
          >
            {isReporting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4 fill-white text-white" />}
            Resumen Semanal L0W
          </button>
          
          <div className="h-px bg-slate-100 w-full" />
        </div>

        <div className="flex-1 overflow-y-auto space-y-6 scrollbar-hide">
          <AnimatePresence>
            {report && (
              <motion.div 
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                className="space-y-4"
              >
                <div className="p-4 bg-orange-50 rounded-2xl border border-orange-100 shadow-inner">
                  <h3 className="text-[11px] font-bold text-orange-800 uppercase tracking-widest flex items-center gap-2 mb-3">
                    <Trophy className="w-3.5 h-3.5" /> Executive Summary
                  </h3>
                  <p className="text-[12px] text-orange-900/80 leading-relaxed font-medium italic">
                    "{report.executive_summary}"
                  </p>
                </div>
                <div className="h-px bg-slate-100 w-full" />
              </motion.div>
            )}
          </AnimatePresence>

          <div className="space-y-3">
            <h4 className="text-[10px] font-bold text-slate-400 uppercase tracking-widest px-2">Historial de Conversaciones</h4>
            <div className="space-y-2">
              {sessions.length === 0 ? (
                <div className="p-4 text-center border-2 border-dashed border-slate-100 rounded-2xl">
                  <p className="text-[10px] font-medium text-slate-400">No hay sesiones previas</p>
                </div>
              ) : (
                sessions.map((s) => (
                  <button
                    key={s.id}
                    onClick={() => loadSessionMessages(s.id)}
                    className={cn(
                      "w-full text-left p-3.5 rounded-2xl transition-all border group relative",
                      sessionId === s.id 
                        ? "bg-orange-50 border-orange-100 shadow-sm" 
                        : "bg-white border-transparent hover:bg-slate-50"
                    )}
                  >
                    <div className="flex items-start gap-3 pr-8">
                      <MessageSquare className={cn(
                        "w-4 h-4 mt-0.5 shrink-0",
                        sessionId === s.id ? "text-orange-500" : "text-slate-400"
                      )} />
                      <div className="min-w-0">
                        <p className={cn(
                          "text-xs font-bold truncate",
                          sessionId === s.id ? "text-orange-800" : "text-slate-600"
                        )}>
                          {s.summary}
                        </p>
                        <p className="text-[9px] font-bold text-slate-400 mt-1">
                          {new Date(s.created_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                    
                    <div 
                      onClick={(e) => deleteSession(e, s.id)}
                      className="absolute right-3 top-1/2 -translate-y-1/2 p-1.5 text-slate-300 hover:text-red-500 hover:bg-red-50 rounded-lg opacity-0 group-hover:opacity-100 transition-all cursor-pointer"
                      title="Eliminar Conversación"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </div>
                  </button>
                ))
              )}
            </div>
          </div>
        </div>

        {user && (
          <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
             <div className="flex items-center gap-2 text-[10px] font-bold text-slate-400 uppercase tracking-tighter">
               <User className="w-3 h-3" />
               Analista
             </div>
             <div className="mt-2 flex items-center justify-between">
                <span className="text-xs font-bold text-slate-800 truncate">{user.username}</span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2 h-2 bg-green-500 rounded-full" />
                  <span className="text-[10px] font-bold text-green-600">ACTIVO</span>
                </span>
             </div>
          </div>
        )}
      </aside>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="flex items-center justify-between px-10 py-5 bg-white border-b border-slate-200">
          <div className="flex flex-col">
            <h2 className="text-sm font-bold text-slate-800">Operational Analysis Console</h2>
            <div className="flex items-center gap-2 mt-1">
              <span className="px-2 py-0.5 bg-slate-100 text-[10px] font-bold text-slate-500 rounded-md">RAG ENABLED</span>
              <span className="px-2 py-0.5 bg-orange-50 text-[10px] font-bold text-[#FF441F] rounded-md uppercase">Live Data</span>
              {totalTokens > 0 && (
                <span className="px-2 py-0.5 bg-blue-50 text-[10px] font-bold text-blue-600 rounded-md uppercase flex items-center gap-1 animate-in fade-in zoom-in duration-500">
                  <Zap className="w-2.5 h-2.5 fill-blue-500" />
                  {totalTokens.toLocaleString()} Tokens
                </span>
              )}
            </div>
          </div>
          <div className="flex items-center gap-4">
             {sessionId && (
               <div className="flex items-center gap-2 px-3 py-1.5 bg-slate-100 rounded-full text-slate-600 text-[11px] font-bold border border-slate-200">
                 <History className="w-3.5 h-3.5" />
                 SESSION #{sessionId}
               </div>
             )}
          </div>
        </header>

        <div className="flex-1 overflow-y-auto p-10 space-y-8 scrollbar-hide">
          <AnimatePresence initial={false}>
            {messages.length === 0 && (
              <div className="h-full flex flex-col items-center justify-center text-center">
                <motion.div 
                  initial={{ scale: 0.9, opacity: 0 }}
                  animate={{ scale: 1, opacity: 0.6 }}
                  className="flex flex-col items-center"
                >
                  <img src={rappiLogo.src} alt="Rappi" className="w-32 h-auto object-contain mb-6" />
                  <h3 className="text-2xl font-bold text-slate-800 tracking-tight">¿Cómo puedo optimizar la operación hoy?</h3>
                  <p className="text-sm text-slate-500 mt-2 max-w-xs">Consulta métricas, detecta anomalías o genera reportes inteligentes.</p>
                </motion.div>

                <div className="mt-12 grid grid-cols-1 md:grid-cols-2 gap-4 max-w-2xl w-full">
                  {[
                    "¿Zonas con mayor Lead Penetration?",
                    "Comparar Wealthy vs Non Wealthy en MX",
                    "Evolución de Gross Profit en Chapinero",
                    "Zonas con bajo Perfect Order y alto Lead",
                    "Zonas con mayor crecimiento de órdenes"
                  ].map((suggestion, i) => (
                    <motion.button
                      key={i}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.1 }}
                      onClick={() => {
                        setInput(suggestion)
                      }}
                      className="p-4 bg-white border border-slate-200 rounded-2xl text-left text-xs font-bold text-slate-600 hover:border-[#FF441F] hover:text-[#FF441F] transition-all shadow-sm hover:shadow-md active:scale-95"
                    >
                      {suggestion}
                    </motion.button>
                  ))}
                </div>
              </div>
            )}
            {messages.map((msg, idx) => (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className={cn(
                  "flex w-full gap-5",
                  msg.role === 'user' ? "justify-end" : "justify-start"
                )}
              >
                <div className={cn(
                  "flex max-w-[85%] gap-4",
                  msg.role === 'user' ? "flex-row-reverse" : "flex-row"
                )}>
                  <div className={cn(
                    "w-11 h-11 rounded-2xl flex items-center justify-center shrink-0 shadow-lg transition-transform hover:scale-105 overflow-hidden",
                    msg.role === 'user' ? "bg-slate-800" : "bg-white border border-slate-100 p-2"
                  )}>
                    {msg.role === 'user' ? (
                      <User className="w-6 h-6 text-white" />
                    ) : (
                      <img src={rappiLogo.src} alt="Bot" className="w-full h-full object-contain scale-150" />
                    )}
                  </div>
                  <div className="flex flex-col gap-2.5">
                    <div className={cn(
                      "px-7 py-5 rounded-[2.5rem] text-sm leading-relaxed shadow-sm transition-all",
                      msg.role === 'user' 
                        ? "bg-slate-800 text-slate-50 rounded-tr-none" 
                        : "bg-white border border-slate-200/60 text-slate-700 rounded-tl-none hover:border-orange-200"
                    )}>
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                      {msg.is_milestone && (
                        <div className="mt-5 pt-4 border-t border-orange-100 flex items-center gap-3 text-[#FF441F] font-extrabold italic bg-orange-50/50 -mx-2 px-2 rounded-lg">
                          <div className="p-1.5 bg-[#FF441F] rounded-lg text-white">
                            <Trophy className="w-3.5 h-3.5" />
                          </div>
                          STRATEGIC INSIGHT CAPTURED
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
          {isLoading && (
            <div className="flex justify-start gap-4">
              <div className="w-11 h-11 rounded-2xl bg-white border border-slate-100 p-2 flex items-center justify-center animate-pulse overflow-hidden">
                <img src={rappiLogo.src} alt="Bot" className="w-full h-full object-contain scale-150" />
              </div>
              <div className="px-8 py-5 bg-white border border-slate-100 rounded-[2rem] rounded-tl-none shadow-sm flex items-center gap-2">
                <div className="flex gap-1.5">
                  <div className="w-2 h-2 bg-[#FF441F] rounded-full animate-bounce [animation-duration:0.8s]" />
                  <div className="w-2 h-2 bg-[#FF441F] rounded-full animate-bounce [animation-duration:0.8s] [animation-delay:0.2s]" />
                  <div className="w-2 h-2 bg-[#FF441F] rounded-full animate-bounce [animation-duration:0.8s] [animation-delay:0.4s]" />
                </div>
                <span className="text-xs font-bold text-slate-400 uppercase ml-2 tracking-widest">Analyzing Ops Data...</span>
              </div>
            </div>
          )}
          {/* Elemento invisible para anclar el scroll */}
          <div ref={messagesEndRef} />
        </div>

        <div className="p-10 bg-gradient-to-t from-white via-white to-transparent">
          <div className="max-w-5xl mx-auto relative group flex items-center">
            <div className="absolute -inset-1 bg-gradient-to-r from-[#FF441F] to-[#e63d1c] rounded-[3rem] blur opacity-10 group-focus-within:opacity-20 transition-opacity" />
            <div className="relative w-full">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                placeholder="Pregunta sobre la operación... ej: 'Zonas con mayor caída en Perfect Orders'"
                className="w-full pl-8 pr-20 py-6 bg-white border border-slate-200 rounded-[2.5rem] shadow-2xl focus:outline-none focus:ring-4 focus:ring-[#FF441F]/10 focus:border-[#FF441F] transition-all text-slate-700 placeholder:text-slate-400 font-medium z-10"
              />
              <button
                onClick={sendMessage}
                disabled={isLoading}
                className="absolute right-3 top-1/2 -translate-y-1/2 p-4 bg-[#FF441F] hover:bg-[#e63d1c] disabled:bg-slate-200 rounded-full text-white shadow-xl shadow-orange-200 transition-all active:scale-90 z-20"
              >
                <Send className="w-6 h-6" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
