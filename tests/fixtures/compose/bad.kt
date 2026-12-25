@Composable fun Bad() {
  IconButton(onClick = f) { Icon(Icons.Default.Close, contentDescription = null) }
  Box(Modifier.size(20.dp).clickable { f() })
  AsyncImage(model = url, contentDescription = "Photo")
  TextField(value = v, onValueChange = f, placeholder = { Text("Email") })
  val a by animateFloatAsState(1f, tween(900, easing = FastOutLinearInEasing))
}
