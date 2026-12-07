import { Link } from 'expo-router';
import { Text } from 'react-native';
import { Card, Screen, Title } from '@/shared/ui';

export default function HomeScreen() {
  return <Screen><Title>Accueil étudiant</Title><Card><Text style={{ color: '#EAF1FB' }}>Bienvenue sur CampusBot.</Text><Link href="/(student)/chat"><Text style={{ color: '#22D3EE', marginTop: 16 }}>Ouvrir le chat</Text></Link><Link href="/(student)/faq"><Text style={{ color: '#22D3EE', marginTop: 16 }}>Rechercher dans la FAQ</Text></Link></Card></Screen>;
}
