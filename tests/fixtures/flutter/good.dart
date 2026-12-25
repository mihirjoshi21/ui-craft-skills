Widget build(BuildContext context) => Column(children: [
  IconButton(tooltip: 'Close', icon: const Icon(Icons.close), onPressed: () {}),
  FutureBuilder(future: load(), builder: (c, s) => s.hasError ? const LoadError() : s.hasData ? Text('${s.data}') : const Skeleton()),
  Image.network(url, errorBuilder: (_, __, ___) => const Initials()),
  TextField(keyboardType: TextInputType.emailAddress, decoration: InputDecoration(labelText: 'Email', hintText: 'sam@example.com')),
  AnimatedOpacity(opacity: 1, duration: MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds: 200), curve: Curves.easeOutCubic, child: x),
]);
