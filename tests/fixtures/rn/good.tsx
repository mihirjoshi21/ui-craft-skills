import { Pressable, TextInput } from "react-native";
export const Good = () => (<View>
  <Pressable accessibilityLabel="Close" hitSlop={12} style={{ height: 20, width: 20 }} onPress={f}><CloseIcon /></Pressable>
  <TextInput accessibilityLabel="Email" keyboardType="email-address" placeholder="sam@example.com" value={email} />
</View>);
