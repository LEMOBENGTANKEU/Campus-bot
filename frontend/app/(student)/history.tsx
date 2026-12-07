import { View, Text, ScrollView, TouchableOpacity, ActivityIndicator, RefreshControl } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { useConversations, useConversation, useDeleteConversations } from '@/features/history/hooks';
import { useState, useEffect } from 'react';
import { Card, Input, Button, Title, Screen } from '@/shared/ui';

export default function HistoryScreen() {
  const navigation = useNavigation();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);
  const { data, isLoading, isError } = useConversations(page, pageSize);
  const { mutate: deleteConversations } = useDeleteConversations();
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    // Refresh on mount
    setPage(1);
  }, []);

  const handleRefresh = () => {
    setRefreshing(true);
    setPage(1);
    const timeout = setTimeout(() => setRefreshing(false), 1000);
  };

  const handleDelete = async () => {
    await deleteConversations();
    setPage(1);
  };

  if (!data) {
    return null; // Initial loading
  }

  if (isError || (data.conversations.length === 0 && page === 1)) {
    return (
      <Screen>
        <Title>Historique</Title>
        <Card>
          <Text style={{ color: '#64748B' }}>Aucune conversation pour le moment.</Text>
        </Card>
      </Screen>
    );
  }

  return (
    <Screen>
      <Title>Historique</Title>
      <ScrollView
        contentContainerStyle={{ padding: 20 }}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={handleRefresh}
            tintColor="#86EFAC"
          />
        }>
        {data.conversations.map((conv: any) => (
          <Card
            key={conv.id}
            style={{ marginBottom: 12, padding: 12 }}
            onPress={() => navigation.navigate('history-conversation', { conversationId: conv.id })}
          >
            <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
              <Text style={{ fontWeight: 'bold', fontSize: 16 }}>{conv.title}</Text>
              <Text style={{ color: '#64748B', fontSize: 12 }}>{conv.lastMessage}</Text>
            </View>
            <Text style={{ color: '#86EFAC', fontSize: 12, marginTop: 4 }}>{conv.lastMessageTime}</Text>
          </Card>
        ))}

        {/* Action button to delete all conversations */}
        <Card style={{ marginTop: 20, padding: 12, backgroundColor: '#EF4444' }}>
          <Text style={{ color: 'white', fontSize: 14 }} onPress={handleDelete}>
            Supprimer tout l'historique
          </Text>
        </Card>
      </ScrollView>
    </Screen>
  );
}
