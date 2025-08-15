'use client';
import { useEffect, useState } from "react";
import { Newspaper, RefreshCcw, Search, Brain } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8010";

export default function Home() {
  const [topic, setTopic] = useState("psicologia");
  const [q, setQ] = useState("");
  const [articles, setArticles] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  const load = async () => {
    setLoading(true);
    const url = new URL(`${API}/articles`);
    if (topic) url.searchParams.set("topic", topic);
    if (q) url.searchParams.set("q", q);
    url.searchParams.set("limit", "30");
    const res = await fetch(url.toString());
    const data = await res.json();
    setArticles(data.articles || []);
    setLoading(false);
  };

  const doRefresh = async () => {
    setRefreshing(true);
    await fetch(`${API}/refresh`, { method: "POST" });
    await load();
    setRefreshing(false);
  };

  useEffect(() => { load(); }, [topic]);

  return (
    <div className="min-h-screen bg-gradient-to-b from-zinc-50 to-white text-zinc-900">
      <header className="sticky top-0 z-10 bg-white/80 backdrop-blur border-b">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center gap-3">
          <div className="flex items-center gap-2 font-semibold">
            <Brain className="w-6 h-6" />
            <span>NewsPsy</span>
          </div>
          <nav className="ml-4 flex gap-2">
            {["psicologia","psicoterapia","neurociencia"].map(t => (
              <button key={t}
                onClick={() => setTopic(t)}
                className={`px-3 py-1.5 rounded-full text-sm border ${topic===t?"bg-zinc-900 text-white":"hover:bg-zinc-100"}`}>
                {t[0].toUpperCase()+t.slice(1)}
              </button>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-2">
            <div className="relative">
              <input
                value={q}
                onChange={e=>setQ(e.target.value)}
                placeholder="Buscar artigos…"
                className="pl-9 pr-24 py-2 rounded-lg border w-80 focus:outline-none focus:ring-2 focus:ring-zinc-300"
              />
              <Search className="w-4 h-4 absolute left-2 top-2.5 text-zinc-500" />
              <button onClick={load}
                className="absolute right-1 top-1 bg-zinc-900 text-white px-3 py-1.5 rounded-md text-sm">
                Buscar
              </button>
            </div>
            <button onClick={doRefresh}
              className="inline-flex items-center gap-2 px-3 py-2 rounded-md border hover:bg-zinc-100">
              <RefreshCcw className={`w-4 h-4 ${refreshing ? "animate-spin" : ""}`} />
              Atualizar
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6">
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {Array.from({length:9}).map((_,i)=>(
              <div key={i} className="border rounded-xl p-4 animate-pulse h-48 bg-zinc-50" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {articles.map((a:any)=>(
              <a key={a.id} href={a.url} target="_blank" rel="noreferrer"
                 className="border rounded-xl overflow-hidden hover:shadow-md transition">
                {a.image_url ? <img src={a.image_url} alt="" className="w-full h-40 object-cover"/> : null}
                <div className="p-4">
                  <div className="text-xs text-zinc-500 mb-1">{a.topic} · {a.author || "—"}</div>
                  <h3 className="font-semibold mb-2 line-clamp-2">{a.title}</h3>
                  <p className="text-sm text-zinc-600 line-clamp-3">{a.summary}</p>
                </div>
              </a>
            ))}
          </div>
        )}
        {!loading && articles.length===0 && (
          <div className="text-center text-zinc-500 py-16">
            <Newspaper className="w-8 h-8 mx-auto mb-2" />
            Nada encontrado ainda. Clique em “Atualizar” para buscar.
          </div>
        )}
      </main>

      <footer className="py-8 text-center text-sm text-zinc-500">
        Feito com ❤️ · Psicologia · Psicoterapia · Neurociência
      </footer>
    </div>
  );
}
