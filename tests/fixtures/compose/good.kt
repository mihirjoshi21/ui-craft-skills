@Composable fun Good() {
  IconButton(onClick = f) { Icon(Icons.Default.Close, contentDescription = "Close") }
  AsyncImage(model = url, contentDescription = "Photo", error = painterResource(R.drawable.person))
  TextField(value = v, onValueChange = f, label = { Text("Email") })
}
