import { useEffect } from 'react';
import { ActivityIndicator, StyleSheet, Text, View } from 'react-native';
import { Redirect } from 'expo-router';
import { useAuthSession } from '@/features/auth/hooks';

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#071326', alignItems: 'center', justifyContent: 'center' },
  text: { color: '#EAF1FB', marginTop: 12, fontSize: 14 },
});

export default function Index() {
  const { status } = useAuthSession();

  if (status === 'loading') {
    return (
      <View style={styles.container}>
        <ActivityIndicator size="large" color="#22D3EE" />
        <Text style={styles.text}>Chargement…</Text>
      </View>
    );
  }

  if (status === 'signedOut') {
    return <Redirect href="/(auth)/login" />;
  }

  // signedIn : redirection selon le rôle (gérée par les layouts)
  return <Redirect href="/(student)/home" />;
}
