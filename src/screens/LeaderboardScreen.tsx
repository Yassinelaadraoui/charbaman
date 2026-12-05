import React, { useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Modal, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { CITIES } from '../game/cities';
import { BackButton, Screen } from '../components/ui';
import { colors } from '../theme';
import { ReportReason, fetchTop, firebaseEnabled, reportScore } from '../services/firebase';
import { ScoreEntry, nameKey } from '../services/storage';
import { cityName, fmt, t } from '../i18n';

type Props = {
  local: Record<string, ScoreEntry[]>;
  hidden: string[]; // names this player blocked
  onBlock: (name: string) => void;
  onUnhideAll: () => void;
  onBack: () => void;
  initial?: string;
};


export function LeaderboardScreen({ local, hidden, onBlock, onUnhideAll, onBack, initial = 'endless' }: Props) {
  const TABS = [{ id: 'endless', name: t('endlessTab') }, ...CITIES.map((c) => ({ id: c.id, name: cityName(c) }))];
  const [tab, setTab] = useState(initial);
  const [rows, setRows] = useState<ScoreEntry[] | null>(null);
  const [online, setOnline] = useState(firebaseEnabled);
  const [picked, setPicked] = useState<ScoreEntry | null>(null); // the row whose report/block menu is open
  const [notice, setNotice] = useState('');

  useEffect(() => {
    let alive = true;
    setRows(null);
    fetchTop(tab).then((r) => {
      if (!alive) return;
      setOnline(r !== null);
      setRows(r ?? local[tab] ?? []);
    });
    return () => {
      alive = false;
    };
  }, [tab, local]);

  // Online rows can be reported or blocked; the phone's own scores are the player's.
  const canFlag = online;
  const shown = rows && canFlag ? rows.filter((r) => !hidden.includes(nameKey(r.name))) : rows;
  const hiddenHere = rows && shown ? rows.length - shown.length : 0;

  const report = async (reason: ReportReason) => {
    const entry = picked;
    setPicked(null);
    if (!entry) return;
    onBlock(entry.name);
    const ok = await reportScore(tab, entry, reason);
    setNotice(ok ? t('lb.thanks') : t('lb.failed'));
  };

  const block = () => {
    if (picked) onBlock(picked.name);
    setPicked(null);
    setNotice(t('lb.blocked'));
  };

  return (
    <LinearGradient colors={[colors.orangeDeep, '#5A2200']} style={{ flex: 1 }}>
      <Screen>
        <BackButton onPress={onBack} />
        <Text style={styles.title}>{t('leaderboard')}</Text>
        <Text style={styles.sub}>{online ? t('worldwide') : t('onPhone')}</Text>
        <View>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8, paddingVertical: 12 }}>
            {TABS.map((tb) => (
              <Pressable key={tb.id} onPress={() => setTab(tb.id)} style={[styles.tab, tab === tb.id && styles.tabOn]} accessibilityRole="tab" accessibilityState={{ selected: tab === tb.id }}>
                <Text style={[styles.tabText, tab === tb.id && { color: colors.orangeDeep }]}>{tb.name}</Text>
              </Pressable>
            ))}
          </ScrollView>
        </View>
        {shown === null ? (
          <ActivityIndicator color={colors.white} style={{ marginTop: 40 }} />
        ) : shown.length === 0 ? (
          <Text style={styles.empty}>{t('noScores')}</Text>
        ) : (
          <FlatList
            data={shown}
            keyExtractor={(item, i) => item.id ?? String(i)}
            contentContainerStyle={{ gap: 8, paddingBottom: 30 }}
            ListHeaderComponent={canFlag ? <Text style={styles.hint}>{t('lb.hint')}</Text> : undefined}
            renderItem={({ item, index }) => (
              <Pressable
                onPress={canFlag ? () => setPicked(item) : undefined}
                disabled={!canFlag}
                accessibilityRole={canFlag ? 'button' : undefined}
                accessibilityLabel={canFlag ? t('lb.options', { name: item.name }) : undefined}
                style={[styles.row, index < 3 && styles.podium]}
              >
                <Text style={styles.rank}>{index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : index + 1}</Text>
                <Text style={styles.name} numberOfLines={1}>{item.name}</Text>
                <Text style={styles.cans}>🍊 {item.cans}</Text>
                <Text style={styles.score}>{fmt(item.score)}</Text>
                {canFlag && <Text style={styles.more}>⋯</Text>}
              </Pressable>
            )}
          />
        )}
        {notice !== '' && (
          <Pressable onPress={() => setNotice('')} style={styles.notice} accessibilityRole="alert">
            <Text style={styles.noticeText}>{notice}</Text>
          </Pressable>
        )}
        {hiddenHere > 0 && (
          <Pressable onPress={onUnhideAll} style={styles.hiddenBar} accessibilityRole="button">
            <Text style={styles.hiddenText}>
              {t('lb.hidden', { n: hiddenHere })} · <Text style={{ textDecorationLine: 'underline' }}>{t('lb.unhide')}</Text>
            </Text>
          </Pressable>
        )}
        <Modal visible={picked !== null} transparent animationType="fade" onRequestClose={() => setPicked(null)}>
          <Pressable style={styles.backdrop} onPress={() => setPicked(null)}>
            <Pressable style={styles.sheet} onPress={() => {}}>
              <Text style={styles.sheetTitle} numberOfLines={1}>{picked?.name}</Text>
              <SheetItem label={t('lb.offensive')} onPress={() => report('offensive')} danger />
              <SheetItem label={t('lb.cheating')} onPress={() => report('cheating')} danger />
              <SheetItem label={t('lb.block')} onPress={block} />
              <SheetItem label={t('cancel')} onPress={() => setPicked(null)} />
            </Pressable>
          </Pressable>
        </Modal>
      </Screen>
    </LinearGradient>
  );
}

function SheetItem({ label, onPress, danger }: { label: string; onPress: () => void; danger?: boolean }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" style={({ pressed }) => [styles.item, pressed && { opacity: 0.6 }]}>
      <Text style={[styles.itemText, danger && { color: colors.orangeDeep }]}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  title: { color: colors.white, fontSize: 32, fontWeight: '900', marginTop: 8 },
  sub: { color: colors.cream, fontWeight: '700' },
  tab: { paddingHorizontal: 14, paddingVertical: 8, borderRadius: 16, borderWidth: 2, borderColor: 'rgba(255,255,255,0.6)' },
  tabOn: { backgroundColor: colors.cream, borderColor: colors.cream },
  tabText: { color: colors.white, fontWeight: '800' },
  empty: { color: colors.cream, textAlign: 'center', marginTop: 40, fontWeight: '700', fontSize: 16 },
  row: { flexDirection: 'row', alignItems: 'center', backgroundColor: 'rgba(255,255,255,0.12)', borderRadius: 14, paddingVertical: 12, paddingHorizontal: 14, gap: 10 },
  podium: { backgroundColor: 'rgba(255,210,63,0.25)' },
  rank: { color: colors.white, fontWeight: '900', width: 30, fontSize: 18, textAlign: 'center' },
  name: { color: colors.white, fontWeight: '800', fontSize: 16, flex: 1 },
  cans: { color: colors.cream, fontWeight: '700' },
  score: { color: colors.gold, fontWeight: '900', fontSize: 18, minWidth: 70, textAlign: 'right' },
  more: { color: colors.cream, fontWeight: '900', fontSize: 18, paddingLeft: 2 },
  hint: { color: colors.cream, fontWeight: '600', fontSize: 13, marginBottom: 2, opacity: 0.85 },
  notice: { backgroundColor: colors.cream, borderRadius: 14, padding: 12, marginBottom: 8 },
  noticeText: { color: colors.ink, fontWeight: '700' },
  hiddenBar: { paddingVertical: 10, alignItems: 'center' },
  hiddenText: { color: colors.cream, fontWeight: '700' },
  backdrop: { flex: 1, backgroundColor: 'rgba(0,0,0,0.5)', justifyContent: 'flex-end', padding: 16 },
  sheet: { backgroundColor: colors.white, borderRadius: 20, padding: 8, paddingBottom: 12, marginBottom: 16 },
  sheetTitle: { color: colors.ink, fontWeight: '900', fontSize: 18, textAlign: 'center', paddingVertical: 12 },
  item: { paddingVertical: 14, alignItems: 'center', borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: 'rgba(0,0,0,0.15)' },
  itemText: { color: colors.ink, fontWeight: '800', fontSize: 16 },
});
