import { useState } from 'react';
import {
  TextInput,
  Text,
  View,
  TouchableOpacity,
  ActivityIndicator,
  StyleSheet,
} from 'react-native';
import { useRouter } from 'expo-router';
import { useLogin } from '@/features/auth/hooks';
import { signIn } from '@/features/auth/session';
import { Screen, Card, Title, Button } from '@/shared/ui';

const styles = StyleSheet.create({
  container: { marginTop: 20 },
  input: {
    backgroundColor: '#1B3158',
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 12,
    color: '#EAF1FB',
    fontSize: 14,
    marginBottom: 12,
  },
  error: { color: '#FB7185', marginBottom: 12, fontSize: 13 },
  link: { color: '#22D3EE', marginTop: 16, fontSize: 14 },
});

export default function LoginScreen() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  const loginMutation = useLogin();

  const handleLogin = async () => {
    setError(null);
    if (!email || !password) {
      setError('E‑mail et mot de passe requis.');
      return;
    }
    try {
      const response = await loginMutation.mutateAsync({ email, password });
      signIn(response as any);
      const role = (response as any).user?.role || 'student';
      router.replace(role === 'student' ? '/(student)/home' : '/(admin)');
    } catch (err: any) {
      setError(
        err.status === 403
          ? "Votre compte est suspendu. Contactez la scolarité."
          : err.status === 401
            ? "E‑mail ou mot de passe incorrect."
            : "Échec de la connexion. Réessayez.",
      );
    }
  };

  if (loginMutation.isPending) {
    return (
      <Screen style={styles.container}>
        <ActivityIndicator size="large" color="#22D3EE" />
      </Screen>
    );
  }

  return (
    <Screen style={styles.container}>
      <Title>Connexion</Title>
      {error && <Text style={styles.error}>{error}</Text>}
      <Card>
        <TextInput
          style={styles.input}
          placeholder="E‑mail"
          value={email}
          onChangeText={setEmail}
          autoCapitalize="none"
          keyboardType="email-address"
        />
        <TextInput
          style={styles.input}
          placeholder="Mot de passe"
          value={password}
          onChangeText={setPassword}
          secureTextEntry
        />
        <Button label="Se connecter" onPress={handleLogin} />
      </Card>
      <TouchableOpacity
        style={{ marginTop: 16 }}
        onPress={() => router.push('/(auth)/register')}
      >
        <Text style={styles.link}>Créer un compte</Text>
      </TouchableOpacity>
    </Screen>
  );
}
