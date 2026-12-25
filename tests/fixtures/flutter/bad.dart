Widget build(BuildContext context) => Column(children: [
  IconButton(icon: const Icon(Icons.close), onPressed: () {}),
  FutureBuilder(future: load(), builder: (c, s) => Text('${s.data}')),
  Image.network(url),
  TextField(decoration: InputDecoration(hintText: 'Email')),
  AnimatedOpacity(opacity: 1, duration: const Duration(milliseconds: 900), curve: Curves.easeIn, child: x),
  GestureDetector(onTap: f, child: SizedBox(height: 20, width: 20, child: x)),
  Container(decoration: BoxDecoration(boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.5))])),
  const Text('Something went wrong'),
]);
