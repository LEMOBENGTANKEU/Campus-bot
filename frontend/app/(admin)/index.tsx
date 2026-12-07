import { View, Text, ScrollView, TouchableOpacity, ActivityIndicator, Switch, TextInput } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { useStats7Days, useStats30Days, usePeriodStats } from '@/features/admin-stats/hooks';
import { useState, useEffect } from 'react';
import { Card, Input, Button, Title, Screen, Label } from '@/shared/ui';

export default function AdminStatsScreen() {
  const navigation = useNavigation();
  const [days, setDays] = useState<'7' | '30'>('7');
  const { data: stats7d, isLoading: loading7d, isError: error7d } = useStats7Days();
  const { data: stats30d, isLoading: loading30d, isError: error30d } = useStats30Days();
  const { data: periodStats, isLoading: loadingPeriod, isError: errorPeriod } = usePeriodStats(days);
  const [error, setError] = useState<string | null>(null);

  const handleSwitchPeriod = () => {
    setDays(days === '7' ? '30' : '7');
  };

  const handleError = () => {
    setError('Erreur de récupération des statistiques');
  };

  if (loading7d || loading30d || loadingPeriod) {
    return (
      <Screen>
        <Title>Dashboard Admin</Title>
        <ActivityIndicator size="large" />
      </Screen>
    );
  }

  if (error7d || error30d || errorPeriod || error) {
    return (
      <Screen>
        <Title>Dashboard Admin</Title>
        <Text style={{ color: '#EF4444', margin: 16 }}>{error || error7d || error30d || error}</Text>
      </Screen>
    );
  }

  const kpis = days === '7' ? periodStats?.kpis : stats30d?.kpis;
  const dailyData = days === '7' ? periodStats?.dailyData : stats30d?.dailyData;

  return (
    <Screen>
      <Title>Dashboard Admin</Title>
      <ScrollView contentContainerStyle={{ padding: 20 }}>
        {/* Period selector */}
        <Card style={{ marginBottom: 20, padding: 12 }}>
          <Text style={{ fontSize: 16, fontWeight: 'bold', marginBottom: 8 }}>Période</Text>
          <Switch
            value={days === '7'}
            onValueChange={() => handleSwitchPeriod()}
          />
          <Label>7 jours</Label>
          <Switch
            value={days === '30'}
            onValueChange={() => handleSwitchPeriod()}
          />
          <Label>30 jours</Label>
        </Card>

        {/* KPIs display */}
        <Card style={{ marginBottom: 20, padding: 16 }}>
          <Text style={{ fontSize: 16, fontWeight: 'bold', marginBottom: 8 }}>KPIs</Text>
          <Label>Nouveaux utilisateurs: {kpis?.newUsers}</Label>
          <Label>Messages envoyés: {kpis?.messagesSent}</Label>
          <Label>Temps de réponse moyen: {kpis?.avgResponseTime} min</Label>
        </Card>

        {/* Daily data table */}
        <Card style={{ marginBottom: 20 }}>
          <Text style={{ fontSize: 16, fontWeight: 'bold', marginBottom: 8 }}>Données quotidiennes</Text>
          {dailyData?.map((day: any) => (
            <Label key={day.date}> {day.date}: {day.newUsers} utilisateurs, {day.messagesSent} messages </Label>
          ))}
        </Card>

        {/* Error display */}
        {error && <Text style={{ color: '#EF4444', marginTop: 8 }}>{error}</Text>}
      </ScrollView>
    </Screen>
  );
}
import { Text } from 'react-native';
import { Card, Screen, Title } from '@/shared/ui';
export default function AdminStatsScreen() { return <Screen><Title>Tableau de bord</Title><Card><Text style={{ color: '#EAF1FB' }}>Statistiques administrateur placeholder.</Text></Card></Screen>; }
