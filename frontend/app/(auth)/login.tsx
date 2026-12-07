import { Link } from 'expo-router';
import { Text } from 'react-native';
import { Button, Screen, Title, Card } from '@/shared/ui';

export default function LoginScreen() {
  return <Screen><Title>Connexion</Title><Card><Text style={{ color: '#EAF1FB', marginBottom: 12 }}>Interface placeholder prête pour l’authentification.</Text><Link href="/(student)/home" asChild><Button label="Continuer en étudiant" onPress={() => {}} /></Link><Link href="/(auth)/register"><Text style={{ color: '#22D3EE', marginTop: 16 }}>Créer un compte</Text></Link></Card></Screen>;
}
