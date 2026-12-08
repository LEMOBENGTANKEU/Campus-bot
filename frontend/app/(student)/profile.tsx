import { View, Text, ScrollView, TouchableOpacity, Switch, ActivityIndicator, TextInput } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { useProfile, useUpdateProfile, useLogout } from '@/features/profile/hooks';
import { useState } from 'react';
import { Card, Input, Button, Title, Screen, Label } from '@/shared/ui';

export default function ProfileScreen() {
  const navigation = useNavigation();
  const { data: profile, isLoading, isError } = useProfile();
  const { mutate: updateProfile } = useUpdateProfile();
  const { mutate: logout } = useLogout();
  const [name, setName] = useState(profile?.full_name || '');
  const [program, setProgram] = useState(profile?.program || '');
  const [language, setLanguage] = useState(profile?.language || 'fr');
  const [theme, setTheme] = useState(profile?.theme || 'system');
  const [notifications, setNotifications] = useState(profile?.notifications_enabled || true);
  const [error, setError] = useState<string | null>(null);

  const handleUpdate = async () => {
    setError(null);
    await updateProfile({ name, program, language, theme, notifications });
  };

  const handleLogout = async () => {
    await logout();
    navigation.replace('/(auth)/login');
  };

  if (isLoading) {
    return (
      <Screen>
        <Title>Profil</Title>
        <Card>
          <ActivityIndicator size="large" />
        </Card>
      </Screen>
    );
  }

  if (isError) {
    return (
      <Screen>
        <Title>Profil</Title>
        <Card>
          <Text style={{ color: '#EF4444' }}>Erreur de chargement du profil.</Text>
        </Card>
      </Screen>
    );
  }

  return (
    <Screen>
      <Title>Profil</Title>
      <ScrollView contentContainerStyle={{ padding: 20 }}>

        {/* Display current profile info */}
        <Card style={{ marginBottom: 20 }}>
          <Text style={{ fontSize: 16, fontWeight: 'bold', marginBottom: 8 }}>Informations personnelles</Text>
          <Label>Nom complet : {name}</Label>
          <Label>Programme : {program}</Label>
          <Label>Niveau d'études : L3</Label>
        </Card>

        {/* Edition form */}
        <Card style={{ marginBottom: 20 }}>
          <Text style={{ fontSize: 16, fontWeight: 'bold', marginBottom: 8 }}>Préférences</Text>

          <Label>Nom complet <TextInput
            value={name}
            onChangeText={setName}
            placeholder="Votre nom complet"
            style={{ height: 50, borderWidth: 1, borderColor: '#94A3B8', borderRadius: 8, paddingHorizontal: 12 }}
          />}

          <Label>Langue <TextInput
            value={language}
            onChangeText={setLanguage}
            placeholder="fr ou en"
            style={{ height: 50, borderWidth: 1, borderColor: '#94A3B8', borderRadius: 8, paddingHorizontal: 12 }}
          />}

          <Label>Thème
            <Switch
              value={theme === 'dark'}
              onValueChange={(val) => setTheme(val ? 'dark' : 'light')}
            />
            Sombre
          </Label>

          <Label>Notifications
            <Switch
              checked={notifications}
              onPress={() => setNotifications(!notifications)}
            />
            Activé
          </Label>
        </Card>

        {/* Action buttons */}
        <Card style={{ marginTop: 20 }}>
          <Button title="Enregistrer les modifications" onPress={handleUpdate} disabled={isLoading} />
          <Button title="Déconnexion" onPress={handleLogout} style={{ backgroundColor: '#EF4444', width: '100%' }} />
        </Card>

        {/* Error display */}
        {error && <Text style={{ color: '#EF4444', marginTop: 8 }}>{error}</Text>}
      </ScrollView>
    </Screen>
  );
}
