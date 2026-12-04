import React, { useEffect, useRef } from 'react';
import { Animated, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { CITIES } from '../game/cities';
import { BackButton, Screen } from '../components/ui';
import { colors } from '../theme';
import { cityName, cityTagline, fmt, lang, t } from '../i18n';

type Props = { unlocked: number; best: Record<string, number>; stars: Record<string, number>; onPick: (i: number) => void; onBack: () => void };

export function CitySelect({ unlocked, best, stars, onPick, onBack }: Props) {
  const anims = useRef(CITIES.map(() => new Animated.Value(0))).current;
  useEffect(() => {
    Animated.stagger(90, anims.map((a) => Animated.spring(a, { toValue: 1, useNativeDriver: true, friction: 7 }))).start();
  }, [anims]);

  const ar = lang() === 'ar'; // Arabic reads from the right, so the score and the stars move to the left

  return (
    <LinearGradient colors={[colors.orangeDeep, '#7A2E00']} style={{ flex: 1 }}>
      <Screen>
        <BackButton onPress={onBack} />
        <Text style={styles.title}>{t('chooseCity')}</Text>
        <Text style={styles.subtitle}>{t('chooseCityHint')}</Text>
        <Text style={styles.starsHint}>{t('stars.hint')}</Text>
        <ScrollView contentContainerStyle={{ gap: 14, paddingBottom: 30 }}>
          {CITIES.map((c, i) => {
            const locked = i >= unlocked;
            const a = anims[i];
            return (
              <Animated.View key={c.id} style={{ opacity: a, transform: [{ translateX: a.interpolate({ inputRange: [0, 1], outputRange: [80, 0] }) }] }}>
                <Pressable disabled={locked} onPress={() => onPick(i)} accessibilityRole="button" accessibilityLabel={`${cityName(c)}${locked ? ', ' + t('locked') : ''}`}>
                  <LinearGradient colors={[c.skyTop, c.skyBottom]} style={[styles.card, locked && { opacity: 0.55 }]}>
                    <View style={styles.cardSkyline}>
                      {[0.5, 0.8, 0.35, 0.95, 0.6, 0.4, 0.7].map((h, k) => (
                        <View key={k} style={{ flex: 1, height: `${h * 100}%`, backgroundColor: k === 3 ? c.accent : c.far, marginHorizontal: 1 }} />
                      ))}
                    </View>
                    <View style={[styles.road, { backgroundColor: c.road[0] }]} />
                    <View style={styles.cardBody}>
                      <Text style={[styles.stage, ar && styles.rtl]}>{t('stage', { n: i + 1 })}</Text>
                      <Text style={[styles.cityName, ar && styles.rtl]}>{cityName(c)}</Text>
                      <Text style={[styles.arabic, ar && styles.rtl]}>{ar ? c.name : c.arabic}</Text>
                      <Text style={[styles.tagline, ar && styles.rtl]}>{locked ? t('locked') : cityTagline(c)}</Text>
                    </View>
                    {!!best[c.id] && <Text style={[styles.best, ar && styles.bestLeft]}>{t('best', { n: fmt(best[c.id]) })}</Text>}
                    {!locked && (
                      <Text style={[styles.stars, ar && styles.starsLeft]} accessibilityLabel={`${stars[c.id] ?? 0} / 3`}>
                        {[0, 1, 2].map((k) => (k < (stars[c.id] ?? 0) ? '★' : '☆')).join('')}
                      </Text>
                    )}
                  </LinearGradient>
                </Pressable>
              </Animated.View>
            );
          })}
        </ScrollView>
      </Screen>
    </LinearGradient>
  );
}

const shadow = { textShadowColor: 'rgba(0,0,0,0.4)', textShadowOffset: { width: 0, height: 2 }, textShadowRadius: 4 };

const styles = StyleSheet.create({
  title: { color: colors.white, fontSize: 32, fontWeight: '900', marginTop: 8 },
  subtitle: { color: colors.cream, fontSize: 14, fontWeight: '600', marginBottom: 16, marginTop: 4 },
  card: { height: 150, borderRadius: 20, overflow: 'hidden', borderWidth: 3, borderColor: 'rgba(255,255,255,0.8)' },
  cardSkyline: { position: 'absolute', right: 0, bottom: 26, width: '55%', height: 70, flexDirection: 'row', alignItems: 'flex-end' },
  road: { position: 'absolute', left: 0, right: 0, bottom: 0, height: 26 },
  cardBody: { padding: 14 },
  stage: { color: colors.white, fontWeight: '900', fontSize: 12, letterSpacing: 2, ...shadow },
  cityName: { color: colors.white, fontWeight: '900', fontSize: 30, ...shadow },
  arabic: { color: colors.white, fontWeight: '700', fontSize: 16, ...shadow },
  tagline: { color: colors.white, fontWeight: '700', fontSize: 13, marginTop: 4, maxWidth: '60%', ...shadow },
  starsHint: { color: colors.gold, fontSize: 12, fontWeight: '800', marginTop: -8, marginBottom: 14 },
  stars: { position: 'absolute', right: 12, top: 40, color: colors.gold, fontSize: 22, fontWeight: '900', ...shadow },
  rtl: { textAlign: 'right', alignSelf: 'flex-end' },
  starsLeft: { right: 'auto', left: 12 },
  bestLeft: { right: 'auto', left: 10 },
  best: { position: 'absolute', right: 10, top: 10, color: colors.ink, backgroundColor: colors.gold, fontWeight: '900', paddingHorizontal: 8, paddingVertical: 3, borderRadius: 10, overflow: 'hidden' },
});
