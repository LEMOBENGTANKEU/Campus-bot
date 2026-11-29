import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View } from 'react-native';

export default function App() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>CampusBot</Text>
      <Text style={styles.subtitle}>Assistant universitaire — socle prêt</Text>
      <StatusBar style="light" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#071326',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 24,
  },
  title: {
    color: '#22D3EE',
    fontSize: 32,
    fontWeight: '800',
  },
  subtitle: {
    color: '#EAF1FB',
    marginTop: 8,
    fontSize: 16,
  },
});
