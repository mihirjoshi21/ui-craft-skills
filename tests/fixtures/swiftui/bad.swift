struct Bad: View {
  var body: some View {
    VStack {
      Button { close() } label: { Image(systemName: "xmark").frame(width: 20, height: 20) }
      AsyncImage(url: url)
      TextField("Email", text: $email)
      Text("Hi").shadow(color: .black.opacity(0.5), radius: 4)
    }.animation(.easeIn(duration: 0.9), value: open)
  }
}
