import { View, Text, ScrollView, TouchableOpacity, Keyboard } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { useConversations, useAsk, useSendMessage } from '@/features/chat/hooks';
import { useState } from 'react';
import { Card, Input, Button, Title, Screen } from '@/shared/ui';
import { useFocusEffect } from '@react-navigation/native';
import { useQueryClient } from '@tanstack/react-query';

export default function ChatScreen() {
  const navigation = useNavigation();
  const [input, setInput] = useState('');
  const { data: conversations, isLoading } = useConversations();
  const { mutate: ask, isPending } = useAsk();
  const { mutate: sendMessage } = useSendMessage();
  const queryClient = useQueryClient();

  useFocusEffect(() => {
    // Ensure conversations are loaded when screen focuses
    queryClient.ensureQueryData(['conversations']);
  });

  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed) return;

    // Send message to conversation or create new one
    sendMessage(trimmed);
    setInput('');

    // Try to ask the question (single ask guarantee)
    ask({ content: trimmed }).then(() => {
      // Response handled via onSuccess in useAsk hook
    });
  };

  const handleFAQ = () => {
    // Navigate to FAQ without importing FAQ file internally
    navigation.navigate('faq');
  };

  if (!conversations) {
    return null; // Loading state
  }

  return (
    <Screen>
      <Title>Chatbot</Title>
      <ScrollView contentContainerStyle={{ padding: 20, flexGrow: 1 }}>
        {/* Conversations list */}
        {conversations.map((conv: any) => (
          <Card key={conv.id} style={{ marginBottom: 12, padding: 12 }}>
            <Text style={{ fontWeight: 'bold', fontSize: 16 }}>{conv.title}</Text>
            <Text style={{ color: '#64748B', fontSize: 14, marginTop: 4 }}>{conv.lastMessage}</Text>
          </Card>
        ))}

        {/* Input area */}
        <Card style={{ padding: 8, position: 'absolute', bottom: 0, width: '100%' }}>
          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
            <Input
              placeholder="Tapez votre message..."
              value={input}
              onChangeText={setInput}
              style={{ flex: 1, borderWidth: 1, borderColor: '#94A3B8', borderRadius: 8, paddingHorizontal: 8 }}
            />
            <Button title="Envoyer" onPress={handleSend} disabled={isPending} />
          </View>
        </Card>

        {/* FAQ button */}
        <TouchableOpacity onPress={handleFAQ} style={{ marginTop: 12, padding: 8, backgroundColor: '#1E40AF', borderRadius: 8 }}>
          <Text style={{ color: 'white', fontSize: 14, textAlign: 'center' }}>FAQ</Text>
        </TouchableOpacity>
      </ScrollView>
    </Screen>
  );
}
