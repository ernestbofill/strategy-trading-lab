import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { api, type StrategyDetail, type TemplateDetail } from '../../api'
import { LoadableScreen } from '../../components/LoadableScreen'
import { PageHeader } from '../../components/PageHeader'
import { PrimaryAction, Screen, ScreenMessage, TopBar } from '../../components/Screen'
import { useLeave } from '../../components/useLeave'
import { strategyPath, strategySettingsPath } from '../dashboard/paths'
import { AdvancedSettingsBody } from '../new-strategy/AdvancedSettingsBody'
import { settingValues, type SettingValues } from '../new-strategy/settings'
import { useTemplate } from '../new-strategy/useTemplate'
import { useT } from '../../i18n/I18n'
import { invalidateAll } from '../../lib/useLoadable'
import { useStrategy } from './useStrategy'
import { useSubmit } from '../../components/useSubmit'

/** Tune the settings for a running strategy (/strategies/:id/settings). */
export function StrategySettings() {
  const t = useT()
  const { id = '' } = useParams<{ id: string }>()
  const strategy = useStrategy(id)
  return (
    <LoadableScreen state={strategy} top={<TopBar up={strategyPath(id)} upLabel="common.up.strategy" aside={null} />} what={t('strategy.what')}>
      {(loadedStrategy) => <StrategySettingsWithTemplate strategy={loadedStrategy} />}
    </LoadableScreen>
  )
}

function StrategySettingsWithTemplate({ strategy }: { strategy: StrategyDetail }) {
  const t = useT()
  // As the version it follows, so "Tested" and "Reset to tested" match what "tuned" on its page compares with.
  const template = useTemplate(strategy.templateKey, strategy.defaultsVersion)
  const top = <TopBar up={strategyPath(strategy.id)} upLabel="common.up.strategy" step={strategy.name} />
  return (
    <LoadableScreen state={template} top={top} what={t('newStrategy.what.template')}>
      {(loadedTemplate) => <StrategySettingsContent strategy={strategy} template={loadedTemplate} />}
    </LoadableScreen>
  )
}

function StrategySettingsContent({ strategy, template }: { strategy: StrategyDetail; template: TemplateDetail }) {
  const t = useT()
  const leave = useLeave(strategyPath(strategy.id))
  const [values, setValues] = useState<SettingValues>(() => settingValues(template, strategy.settings ?? {}))
  const { busy: saving, line, run } = useSubmit(t('strategy.settings.saveFailed'))
  const error = line?.text
  const top = <TopBar up={strategyPath(strategy.id)} upLabel="common.up.strategy" step={strategy.name} />

  if (template.settings.length === 0) {
    return (
      <Screen top={top}>
        <PageHeader title={t('newStrategy.advanced.title')} />
        <ScreenMessage>{t('newStrategy.advanced.later')}</ScreenMessage>
      </Screen>
    )
  }

  const save = async () => {
    // Only the rules changed here: the API keeps the others as the strategy has them, so a move to a new template version made
    // while this page was open isn't undone (they would read as tuned and stop following).
    const own = settingValues(template, strategy.settings ?? {})
    const changed = Object.fromEntries(Object.entries(values).filter(([key, value]) => own[key] !== value))
    if (!(await run(() => api.updateStrategySettings(strategy.id, changed)))) return
    invalidateAll()
    leave()
  }

  return (
    <Screen top={top} note={t('common.disclaimer')}>
      <PageHeader title={t('newStrategy.advanced.title')} lead={t('newStrategy.advanced.lead')} />
      {error && (
        <ScreenMessage>
          <span role="alert">{error}</span>
        </ScreenMessage>
      )}
      <AdvancedSettingsBody
        template={template}
        values={values}
        onChange={setValues}
        backtest={{ saved: settingValues(template, strategy.settings ?? {}), strategyId: strategy.id, from: strategySettingsPath(strategy.id) }}
        action={
          <PrimaryAction onClick={() => void save()} disabled={saving}>
            {saving ? t('strategy.settings.saving') : t('newStrategy.advanced.save')}
          </PrimaryAction>
        }
      />
    </Screen>
  )
}
