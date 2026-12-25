import { Pressable, TextInput } from "react-native";
export const Bad = () => (<View>
  <Pressable style={{ height: 20, width: 20 }} onPress={f}><CloseIcon /></Pressable>
  <TextInput placeholder="Email" value={email} />
</View>);
