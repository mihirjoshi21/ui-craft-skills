/** An <img> in a comment is not an image. */
export function Good() {
  const { data, isPending, isError, refetch } = useQuery({ queryKey: ["x"], queryFn: load });
  if (isPending) return <InvoiceSkeleton />;
  if (isError) return <p role="alert">Invoices did not load. <button onClick={() => refetch()}>Load invoices again</button></p>;
  return (
    <main className="min-h-dvh">
      <label htmlFor="email">Email</label>
      <input id="email" type="email" autoComplete="email" placeholder="sam@example.com" className="text-base focus-visible:ring-2 outline-none" />
      <input type="file" accept="image/*" /><img src="a.png" alt="" width="40" height="40" />
      <button aria-label="Close" className="size-11"><XIcon /></button>
      <button>Send invoice</button>
    </main>
  );
}
