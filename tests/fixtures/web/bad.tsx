export function Bad() {
  const { data } = useQuery({ queryKey: ["x"], queryFn: load });
  return (
    <main className="min-h-screen">
      <span className="rounded-full text-xs uppercase tracking-wide">New</span>
      <h1 className="bg-clip-text bg-gradient-to-r from-purple-500 to-blue-500">Supercharge your workflow</h1>
      <Sparkles /> <p>Trusted by 10,000+ teams</p>
      <button className="outline-none" onClick={() => a > b}>Get started</button> <a href="/x">Learn more</a>
      <motion.div initial={{ opacity: 0, scale: 0 }} />
    </main>
  );
}
