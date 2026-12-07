import { Redirect, Tabs } from 'expo-router';
import { canAccessRoute, mockSession } from '@/navigation/guards';

export default function AdminLayout() {
  if (!mockSession.authenticated || !canAccessRoute(mockSession.role, 'admin')) return <Redirect href="/(auth)/login" />;
  return <Tabs screenOptions={{ headerShown: true, tabBarActiveTintColor: '#22D3EE' }}><Tabs.Screen name="index" options={{ title: 'Stats' }} /><Tabs.Screen name="faqs" options={{ title: 'FAQ' }} /><Tabs.Screen name="categories" options={{ title: 'Catégories' }} /><Tabs.Screen name="users" options={{ title: 'Utilisateurs' }} /></Tabs>;
}
