import { Redirect, Tabs } from 'expo-router';
import { canAccessRoute, mockSession } from '@/navigation/guards';

export default function StudentLayout() {
  if (!mockSession.authenticated || !canAccessRoute(mockSession.role, 'student')) return <Redirect href="/(auth)/login" />;
  return <Tabs screenOptions={{ headerShown: true, tabBarActiveTintColor: '#22D3EE' }}><Tabs.Screen name="home" options={{ title: 'Accueil' }} /><Tabs.Screen name="chat" options={{ title: 'Chat' }} /><Tabs.Screen name="history" options={{ title: 'Historique' }} /><Tabs.Screen name="profile" options={{ title: 'Profil' }} /><Tabs.Screen name="faq" options={{ href: null }} /></Tabs>;
}
