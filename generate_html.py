html_template = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CIO Executive Dashboard - Backlog Data Science</title>
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- React & ReactDOM -->
    <script crossorigin src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <!-- Babel -->
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <!-- Recharts -->
    <script src="https://unpkg.com/prop-types/prop-types.min.js"></script>
    <script src="https://unpkg.com/recharts/umd/Recharts.js"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        body { font-family: 'Inter', sans-serif; background-color: #0f172a; color: #f8fafc; }
        .glass { background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.1); }
        .stale-row { background: rgba(239, 68, 68, 0.15); border-left: 4px solid #ef4444; }
        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: #0f172a; }
        ::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: #475569; }
    </style>
</head>
<body class="p-6">
    <div id="root"></div>

    <script type="text/babel">
        const { useState, useMemo } = React;
        const { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } = window.Recharts;

        // INJECTED_DATA_HERE
        
        function Dashboard() {
            const [filterLinea, setFilterLinea] = useState("All");
            const [filterObjetivo, setFilterObjetivo] = useState("All");

            // Lookahead computations
            const lookahead = React.useMemo(() => {
                const today = new Date();
                const nextWeek = new Date();
                nextWeek.setDate(today.getDate() + 7);
                return dashboardData.records.filter(r => {
                    if (!r.FechaEntrega || r.FechaEntrega === "1900-01-01" || r.FechaEntrega.includes("Definir") || r.FechaEntrega.includes("-")) return false;
                    const d = new Date(r.FechaEntrega);
                    return d >= today && d <= nextWeek;
                });
            }, []);

            // Filtering logic
            const filteredRecords = dashboardData.records.filter(r => {
                return (filterLinea === "All" || r.LineaNegocio === filterLinea) &&
                       (filterObjetivo === "All" || r.ObjetivoGlobal === filterObjetivo);
            });

            // Unique options for dropdowns
            const lineasOptions = ["All", ...new Set(dashboardData.records.map(r => r.LineaNegocio))];
            const objOptions = ["All", ...new Set(filteredRecords.map(r => r.ObjetivoGlobal))];

            // Charts data preparation
            const chartData = Object.entries(dashboardData.resp_stats).map(([name, stats]) => ({
                name,
                Pendientes: stats.pendientes,
                Estancados: stats.estancados,
                Total: stats.total
            })).sort((a,b) => b.Total - a.Total);

            const bottlenecks = filteredRecords.filter(r => r.IsStale).sort((a,b) => b.StaleDays - a.StaleDays);

            return (
                <div className="max-w-7xl mx-auto space-y-6">
                    <header className="flex items-center justify-between">
                        <div>
                            <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400">CIO Executive Dashboard</h1>
                            <p className="text-slate-400 mt-1">Data Science Backlog Intelligence</p>
                        </div>
                        <div className="glass px-4 py-2 rounded-lg shadow-lg flex gap-4">
                            <div>
                                <label className="text-xs text-slate-400 block mb-1 uppercase font-semibold">Línea de Negocio</label>
                                <select className="bg-slate-800 border border-slate-600 text-white text-sm rounded px-2 py-1 outline-none focus:border-blue-500 w-48"
                                    value={filterLinea} onChange={e => {setFilterLinea(e.target.value); setFilterObjetivo("All");}}>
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
                    </header>

                    {/* KPI Cards */}
                    <div className="grid grid-cols-4 gap-6">
                        <div className="glass p-5 rounded-xl border-l-4 border-blue-500 flex flex-col justify-between">
                            <h3 className="text-slate-400 text-sm font-semibold uppercase tracking-wider">Hitos Finalizados</h3>
                            <div className="text-4xl font-bold mt-2">0 <span className="text-sm text-slate-500 font-normal">/ 68</span></div>
                            <span className="text-xs text-red-400 mt-2">▼ 0% vs sem. ant.</span>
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
                            <h3 className="text-slate-400 text-sm font-semibold uppercase tracking-wider">Cuellos de Botella</h3>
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
                                    <XAxis dataKey="name" tick={{fill: '#94a3b8', fontSize: 11}} />
                                    <YAxis tick={{fill: '#94a3b8'}} />
                                    <Tooltip contentStyle={{backgroundColor: '#1e293b', borderColor: '#334155', color: '#f8fafc'}} />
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
                                    .sort((a,b) => b[1].estancados - a[1].estancados)
                                    .map(([name, stat]) => (
                                    <div key={name} className="bg-slate-800/50 p-3 rounded-lg border border-slate-700 flex justify-between items-center">
                                        <div className="truncate pr-4 flex-1">
                                            <p className="text-sm font-semibold truncate" title={name}>{name}</p>
                                            <div className="w-full bg-slate-700 h-1.5 mt-2 rounded-full overflow-hidden">
                                                <div className="bg-red-500 h-full" style={{ width: `${(stat.estancados / stat.total)*100}%` }}></div>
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
                            <span className="w-2 h-2 rounded-full bg-red-500 animate-pulse"></span> Alertas Críticas: Cuellos de Botella ({bottlenecks.length})
                        </h3>
                        <div className="overflow-x-auto">
                            <table className="w-full text-sm text-left">
                                <thead className="text-xs text-slate-400 uppercase bg-slate-800/50">
                                    <tr>
                                        <th className="px-4 py-3 rounded-tl-lg">Objetivo</th>
                                        <th className="px-4 py-3">Responsable</th>
                                        <th className="px-4 py-3">Fase Cambio</th>
                                        <th className="px-4 py-3">Días Estancado</th>
                                        <th className="px-4 py-3 rounded-tr-lg">Línea</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {bottlenecks.map((b, i) => (
                                        <tr key={i} className="border-b border-slate-700/50 hover:bg-slate-800/30 stale-row transition-colors">
                                            <td className="px-4 py-3 font-medium truncate max-w-xs" title={b.KeyResult}>{b.ObjetivoGlobal}</td>
                                            <td className="px-4 py-3 text-slate-300">{b.Responsable}</td>
                                            <td className="px-4 py-3">{b.FechaCambioFase}</td>
                                            <td className="px-4 py-3">
                                                <span className="bg-red-900/40 text-red-400 px-2 py-1 rounded text-xs font-bold w-12 text-center inline-block">{b.StaleDays} días</span>
                                            </td>
                                            <td className="px-4 py-3 text-slate-400 text-xs truncate max-w-[150px]" title={b.LineaNegocio}>{b.LineaNegocio}</td>
                                        </tr>
                                    ))}
                                    {bottlenecks.length === 0 && (
                                        <tr><td colSpan="5" className="text-center py-6 text-slate-500">Ningún cuello de botella detectado para estos filtros.</td></tr>
                                    )}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            );
        }

        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<Dashboard />);
    </script>
</body>
</html>
"""

import json

with open("data_summary2.json", "r", encoding="utf-8") as f:
    data = json.load(f)

json_str = json.dumps(data, ensure_ascii=False)
html_content = html_template.replace("// INJECTED_DATA_HERE", f"const dashboardData = {json_str};")

with open("cio_dashboard.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("Dashboard HTML created successfully!")
