import { useState } from 'react';
import {
  TextInput,
  Text,
  TouchableOpacity,
  ActivityIndicator,
  StyleSheet,
} from 'react-native';
import { useRouter } from 'expo-router';
import { useRegister } from '@/features/auth/hooks';
import { signIn } from '@/features/auth/session';
import { Screen, Card, Title, Button } from '@/shared/ui';

const styles = StyleSheet.create({
  container: { marginTop: 12 },
  input: {
    backgroundColor: '#1B3158',
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 12,
    color: '#EAF1FB',
    fontSize: 14,
    marginBottom: 10,
  },
  error: { color: '#FB7185', marginBottom: 10, fontSize: 13 },
  link: { color: '#22D3EE', marginTop: 16, fontSize: 14 },
});

export default function RegisterScreen() {
  const [form, setForm] = useState({
    email: '',
    matricule: '',
    full_name: '',
    program: '',
    study_level: '',
    password: '',
  });
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  const registerMutation = useRegister();

  const handleRegister = async () => {
    setError(null);
    if (!form.email || !form.password || !form.full_name || !form.matricule || !form.program) {
      setError('Tous les champs obligatoires doivent être remplis.');
      return;
    }
    if (form.password.length < 8) {
      setError('Le mot de passe doit contenir au moins 8 caractères.');
      return;
    }
    try {
      const response = await registerMutation.mutateAsync({
        email: form.email,
        matricule: form.matricule,
        full_name: form.full_name,
        program: form.program,
        study_level: form.study_level || undefined,
        password: form.password,
      });
      signIn(response as any);
      router.replace('/(student)/home');
    } catch (err: any) {
      if (err.status === 409) {
        setError('Cet e‑mail ou ce matricule est déjà utilisé.');
      } else {
        setError("Échec de l'inscription. Réessayez.");
      }
    }
  };

  if (registerMutation.isPending) {
    return (
      <Screen style={styles.container}>
        <ActivityIndicator size="large" color="#22D3EE" />
      </Screen>
    );
  }

  return (
    <Screen style={styles.container}>
      <Title>Inscription</Title>
      {error && <Text style={styles.error}>{error}</Text>}
      <Card>
        <TextInput
          style={styles.input}
          placeholder="E‑mail"
          value={form.email}
          onChangeText={(e) => setForm({ ...form, email: e })}
          autoCapitalize="none"
          keyboardType="email-address"
        />
        <TextInput
          style={styles.input}
          placeholder="Matricule (ex. UHY24001)"
          value={form.matricule}
          onChangeText={(e) => setForm({ ...form, matricule: e })}
          autoCapitalize="characters"
        />
        <TextInput
          style={styles.input}
          placeholder="Nom complet"
          value={form.full_name}
          onChangeText={(e) => setForm({ ...form, full_name: e })}
        />
        <TextInput
          style={styles.input}
          placeholder="Programme"
          value={form.program}
          onChangeText={(e) => setForm({ ...form, program: e })}
        />
        <TextInput
          style={styles.input}
          placeholder="Niveau d’études (optionnel)"
          value={form.study_level}
          onChangeText={(e) => setForm({ ...form, study_level: e })}
        />
        <TextInput
          style={styles.input}
          placeholder="Mot de passe (8 car. min.)"
          value={form.password}
          onChangeText={(e) => setForm({ ...form, password: e })}
          secureTextEntry
        />
        <Button label="Créer mon compte" onPress={handleRegister} />
      </Card>
      <TouchableOpacity
        style={{ marginTop: 16 }}
        onPress={() => router.push('/(auth)/login')}
      >
        <Text style={styles.link}>Déjà un compte ? Se connecter</Text>
      </TouchableOpacity>
    </Screen>
  );
}
