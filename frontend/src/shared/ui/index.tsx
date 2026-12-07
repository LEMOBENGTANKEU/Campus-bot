import React from 'react';
import { Pressable, StyleSheet, Text, View, ViewProps } from 'react-native';
import { theme } from '../theme';

export function Screen({ children, style }: ViewProps) {
  return <View style={[styles.screen, style]}>{children}</View>;
}

export function Card({ children, style }: ViewProps) {
  return <View style={[styles.card, style]}>{children}</View>;
}

export function Title({ children }: { children: React.ReactNode }) {
  return <Text style={styles.title}>{children}</Text>;
}

export function Button({ label, onPress }: { label: string; onPress: () => void }) {
  return <Pressable onPress={onPress} style={({ pressed }) => [styles.button, pressed && styles.pressed]}><Text style={styles.buttonText}>{label}</Text></Pressable>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: theme.colors.background, padding: theme.spacing.lg },
  card: { backgroundColor: theme.colors.surface, borderRadius: theme.radius.lg, borderWidth: 1, borderColor: theme.colors.border, padding: theme.spacing.lg },
  title: { color: theme.colors.text, fontSize: 28, fontWeight: '800', marginBottom: theme.spacing.md },
  button: { backgroundColor: theme.colors.primary, borderRadius: theme.radius.md, alignItems: 'center', paddingVertical: 14, marginTop: theme.spacing.sm },
  pressed: { opacity: 0.75 }, buttonText: { color: '#071326', fontSize: 16, fontWeight: '800' },
});
