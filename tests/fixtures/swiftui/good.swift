struct Good: View {
  @Environment(\.accessibilityReduceMotion) var reduceMotion
  var body: some View {
    VStack {
      Button { close() } label: { Image(systemName: "xmark").frame(width: 44, height: 44) }.accessibilityLabel("Close")
      AsyncImage(url: url) { phase in PhotoView(phase) }
      TextField("Email", text: $email).keyboardType(.emailAddress)
    }.animation(reduceMotion ? nil : .easeOut(duration: 0.2), value: open)
  }
}
