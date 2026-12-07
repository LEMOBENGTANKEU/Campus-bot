import { Link } from 'expo-router';
import { Text } from 'react-native';
import { Card, Screen, Title } from '@/shared/ui';
export default function FAQScreen() { return <Screen><Title>FAQ</Title><Card><Text style={{ color: '#EAF1FB' }}>Recherche de réponses.</Text><Link href="/(student)/faq/detail"><Text style={{ color: '#22D3EE', marginTop: 16 }}>Voir un détail</Text></Link></Card></Screen>; }
