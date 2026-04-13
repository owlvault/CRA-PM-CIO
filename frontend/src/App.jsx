import { useState, useMemo, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { RefreshCw, AlertCircle, CheckCircle2, Clock, GitCommit } from 'lucide-react'

function App() {
  const [dashboardData, setDashboardData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [filterLinea, setFilterLinea] = useState("All")
  const [filterObjetivo, setFilterObjetivo] = useState("All")

  const fetchData = async () => {
    setLoading(true)
    setError(null)
    try {
      const resp = await fetch('http://localhost:8000/api/backlog')
      if (!resp.ok) {
        throw new Error(`Error del servidor: ${resp.status}`)
      }
      const data = await resp.json()
      setDashboardData(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  // Lookahead computations
  const lookahead = useMemo(() => {
    if (!dashboardData) return []
    const today = new Date()
    const nextWeek = new Date()
    nextWeek.setDate(today.getDate() + 7)
    return dashboardData.records.filter(r => {
      if (!r.FechaEntrega || r.FechaEntrega === "1900-01-01" || r.FechaEntrega.includes("Definir") || r.FechaEntrega.includes("-")) return false
      const d = new Date(r.FechaEntrega)
      return d >= today && d <= nextWeek
    })
  }, [dashboardData])

  const filteredRecords = useMemo(() => {
    if (!dashboardData) return []
    return dashboardData.records.filter(r => {
      return (filterLinea === "All" || r.LineaNegocio === filterLinea) &&
             (filterObjetivo === "All" || r.ObjetivoGlobal === filterObjetivo)
    })
  }, [dashboardData, filterLinea, filterObjetivo])

  const totalFinalizados = useMemo(() => {
    if (!dashboardData) return 0;
    return dashboardData.records.filter(r => (r.Estado || "").toLowerCase().includes("finalizado")).length;
  }, [dashboardData])

  if (loading && !dashboardData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-900 border-l-4">
        <div className="flex flex-col items-center glass p-8 rounded-2xl">
          <RefreshCw className="w-12 h-12 text-blue-500 animate-spin mb-4" />
          <h2 className="text-xl font-bold text-white">Extrayendo datos de Excel...</h2>
        </div>
      </div>
    )
  }

  if (error && !dashboardData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-900">
        <div className="glass p-8 rounded-2xl max-w-lg border-l-4 border-red-500">
          <AlertCircle className="w-12 h-12 text-red-500 mb-4" />
          <h2 className="text-xl font-bold text-white mb-2">Error de conexión</h2>
          <p className="text-slate-400">{error}</p>
          <p className="text-sm text-slate-500 mt-4">Asegúrate de que el servidor FastAPI esté corriendo en el puerto 8000 y el archivo Excel exista.</p>
          <button onClick={fetchData} className="mt-6 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded text-white font-medium flex items-center gap-2">
            <RefreshCw className="w-4 h-4" /> Reintentar
          </button>
        </div>
      </div>
    )
  }

  const lineasOptions = ["All", ...new Set(dashboardData.records.map(r => r.LineaNegocio))]
  const objOptions = ["All", ...new Set(filteredRecords.map(r => r.ObjetivoGlobal))]

  const chartData = Object.entries(dashboardData.resp_stats).map(([name, stats]) => ({
    name,
    Pendientes: stats.pendientes,
    Estancados: stats.estancados,
    Total: stats.total
  })).sort((a, b) => b.Total - a.Total)

  const bottlenecks = filteredRecords.filter(r => r.IsStale).sort((a, b) => b.StaleDays - a.StaleDays)

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400 flex items-center gap-3">
            <GitCommit className="text-blue-500" /> CIO Executive Dashboard
          </h1>
          <p className="text-slate-400 mt-1">Data Science Backlog Intelligence</p>
        </div>
        <div className="flex gap-4 items-center">
          <div className="glass px-4 py-3 rounded-lg shadow-lg flex gap-4">
            <div>
              <label className="text-xs text-slate-400 block mb-1 uppercase font-semibold">Línea de Negocio</label>
              <select className="bg-slate-800 border border-slate-600 text-white text-sm rounded px-2 py-1 outline-none focus:border-blue-500 w-48"
                value={filterLinea} onChange={e => { setFilterLinea(e.target.value); setFilterObjetivo("All"); }}>
                {lineasOptions.map(l => <option key={l} value={l}>{l}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-400 block mb-1 uppercase font-semibold">Objetivo Global</label>
              <select className="bg-slate-800 border border-slate-600 text-white text-sm rounded px-2 py-1 outline-none focus:border-blue-500 w-48"
                value={filterObjetivo} onChange={e => setFilterObjetivo(e.target.value)}>
                {objOptions.map(o => <option key={o} value={o}>{o}</option>)}
              </select>
            </div>
          </div>
          <button onClick={fetchData} disabled={loading} className="glass p-3 rounded-lg hover:bg-slate-800 transition-colors flex items-center justify-center">
             <RefreshCw className={`w-5 h-5 text-slate-300 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </header>

      {/* KPI Cards */}
      <div className="grid grid-cols-4 gap-6">
        <div className="glass p-5 rounded-xl border-l-4 border-blue-500 flex flex-col justify-between">
          <h3 className="text-slate-400 text-sm font-semibold uppercase tracking-wider flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-blue-500"/>
            Hitos Finalizados
          </h3>
          <div className="text-4xl font-bold mt-2">{totalFinalizados} <span className="text-sm text-slate-500 font-normal">/ {dashboardData.records.length}</span></div>
          <span className="text-xs text-emerald-500 mt-2">Verificados</span>
        </div>
        <div className="glass p-5 rounded-xl border-l-4 border-emerald-500 flex flex-col justify-between">
          <h3 className="text-slate-400 text-sm font-semibold uppercase tracking-wider">Look-Ahead (Semana)</h3>
          <div className="text-4xl font-bold mt-2">{lookahead.length}</div>
          <span className="text-xs text-emerald-400 mt-2">Entregas Comprometidas</span>
        </div>
        <div className="glass p-5 rounded-xl border-l-4 border-purple-500 flex flex-col justify-between">
          <h3 className="text-slate-400 text-sm font-semibold uppercase tracking-wider">Tareas Activas</h3>
          <div className="text-4xl font-bold mt-2 text-purple-300">{filteredRecords.length}</div>
          <span className="text-xs text-slate-400 mt-2">En ejecución</span>
        </div>
        <div className="glass p-5 rounded-xl border-l-4 border-red-500 flex flex-col justify-between">
          <h3 className="text-slate-400 text-sm font-semibold uppercase tracking-wider flex items-center gap-2">
            <Clock className="w-4 h-4 text-red-500"/>
            Cuellos de Botella
          </h3>
          <div className="text-4xl font-bold mt-2 text-red-400">{bottlenecks.length}</div>
          <span className="text-xs text-red-400 mt-2">Tareas estancadas &gt; 5 días</span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-6">
        {/* CHART: Desempeño */}
        <div className="glass p-5 rounded-xl h-96">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-blue-500"></span> Matriz de Desempeño (Responsables)
          </h3>
          <ResponsiveContainer width="100%" height="90%">
            <BarChart data={chartData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
              <YAxis tick={{ fill: '#94a3b8' }} />
              <Tooltip contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f8fafc' }} />
              <Legend />
              <Bar dataKey="Pendientes" stackId="a" fill="#3b82f6" radius={[0, 0, 4, 4]} />
              <Bar dataKey="Estancados" stackId="a" fill="#ef4444" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* LIST: ESTADO OBJETIVOS */}
        <div className="glass p-5 rounded-xl h-96 overflow-hidden flex flex-col">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-500"></span> Salud de Objetivos Globales
          </h3>
          <div className="overflow-y-auto flex-1 pr-2 space-y-3">
            {Object.entries(dashboardData.objetivos_stats)
              .filter(([name]) => filterObjetivo === "All" || name === filterObjetivo)
              .sort((a, b) => b[1].estancados - a[1].estancados)
              .map(([name, stat]) => (
                <div key={name} className="bg-slate-800/50 p-3 rounded-lg border border-slate-700 flex justify-between items-center">
                  <div className="truncate pr-4 flex-1">
                    <p className="text-sm font-semibold truncate" title={name}>{name}</p>
                    <div className="w-full bg-slate-700 h-1.5 mt-2 rounded-full overflow-hidden">
                      <div className="bg-red-500 h-full" style={{ width: `${(stat.estancados / stat.total) * 100}%` }}></div>
                    </div>
                  </div>
                  <div className="text-right flex-shrink-0">
                    <span className="text-lg font-bold block">{stat.total}</span>
                    <span className="text-xs text-slate-400">Total</span>
                  </div>
                </div>
              ))}
          </div>
        </div>
      </div>

      {/* ALERTS TABLE */}
      <div className="glass p-5 rounded-xl">
        <h3 className="text-lg font-semibold mb-4 text-red-400 flex items-center gap-2">
          <AlertCircle className="w-5 h-5 text-red-500 animate-pulse" /> Alertas Críticas: Cuellos de Botella ({bottlenecks.length})
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-400 uppercase bg-slate-800/50">
              <tr>
                <th className="px-4 py-3 rounded-tl-lg">Objetivo</th>
                <th className="px-4 py-3">Responsable</th>
                <th className="px-4 py-3 text-center">Data Health</th>
                <th className="px-4 py-3 text-center">NLP Effort</th>
                <th className="px-4 py-3 text-center">Surv. Risk</th>
                <th className="px-4 py-3 text-center">Estancado</th>
                <th className="px-4 py-3 rounded-tr-lg">Línea</th>
              </tr>
            </thead>
            <tbody>
              {bottlenecks.map((b, i) => (
                <tr key={i} className="border-b border-slate-700/50 hover:bg-slate-800/30 stale-row transition-colors">
                  <td className="px-4 py-3 font-medium truncate max-w-xs" title={b.KeyResult}>{b.ObjetivoGlobal}</td>
                  <td className="px-4 py-3 text-slate-300">{b.Responsable}</td>
                  <td className="px-4 py-3 text-center">
                    <span className={`text-xs font-bold px-2 py-1 rounded ${b.Completeness < 50 ? 'bg-red-900/60 text-red-300' : 'bg-emerald-900/60 text-emerald-300'}`}>{b.Completeness}%</span>
                  </td>
                  <td className="px-4 py-3 text-center">
                     <span className={`text-xs font-bold ${b.NLP_Effort === 'Alto' ? 'text-orange-400' : 'text-slate-400'}`}>{b.NLP_Effort}</span>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span className={`px-2 py-1 rounded text-xs font-bold ${b.Risk === 'Crítico (Muy Alto Riesgo)' ? 'bg-red-500 text-white animate-pulse' : b.Risk === 'Alto' ? 'bg-orange-500 text-white' : b.Risk === 'Medio' ? 'bg-yellow-500/80 text-yellow-100' : 'bg-emerald-500/80 text-emerald-100'}`}>
                      {b.Risk}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span className="bg-red-900/40 text-red-400 px-2 py-1 rounded text-xs font-bold w-12 text-center inline-block">
                      {b.StaleDays}d
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-400 text-xs truncate max-w-[150px]" title={b.LineaNegocio}>
                    {b.LineaNegocio}
                  </td>
                </tr>
              ))}
              {bottlenecks.length === 0 && (
                <tr><td colSpan="5" className="text-center py-6 text-slate-500 border-none font-medium text-sm">Ningún cuello de botella detectado para estos filtros. 🎉</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default App
