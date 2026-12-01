import { useId, useState, type FormEvent } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api, type AdminTemplate, type AdminTemplateAsset, type AdminTemplateVersion, type BacktestDefaults } from '../../api'
import { SelectField, TextField } from '../../components/Field'
import { PageHeader } from '../../components/PageHeader'
import { Tabs } from '../../components/Tabs'
import { tabPanel } from '../../components/tabPanel'
import { Loaded } from '../../components/Loaded'
import { Screen } from '../../components/Screen'
import { AdminTopBar } from './AdminTopBar'
import { adminCacheKeys } from './cacheKeys'
import { formatRate, isoDate } from '../../lib/format'
import { invalidate, update, useLoadable } from '../../lib/useLoadable'
import { AssetPicker } from '../new-strategy/review/AssetPicker'
import { templateCacheKey, templatesCacheKey } from '../new-strategy/useTemplate'
import styles from './AdminTemplates.module.css'
import { Button } from '../../components/Button'
import { useSubmit } from '../../components/useSubmit'
import { DEFAULT_KEYS, TEST_LABELS } from '../backtest/backtestView'

/** The setting's sentence with a blank for its value: "Rose at least _% from its low". */
const labelOf = (sentence: string, value: string) => sentence.replace('{value}', value.replace('{n}', '_'))

/** The typed text as a number, or NaN: the API says what is wrong with it. */
const numberOf = (text: string) => (text.trim() === '' ? Number.NaN : Number(text.replace(',', '.')))

/** "v3 · 2026-11-08 · active · 4 running": what the version picker lists. */
function versionLabel(v: AdminTemplateVersion): string {
  const parts = [`v${v.version}`, v.version === 1 ? 'tested' : isoDate(new Date(v.createdAt))]
  if (v.active) parts.push('active')
  if (v.strategies > 0) parts.push(`${v.strategies} running`)
  return parts.join(' · ')
}

/** What the save says: the version now active, and the running strategies it moved or couldn't. */
function followedNote(next: AdminTemplate, show: number): string {
  const { moved = 0, kept = 0 } = next.followed ?? {}
  const strategies = (n: number) => `${n} running ${n === 1 ? 'strategy' : 'strategies'}`
  const parts = [`v${show} is active. New strategies start with it.`]
  if (moved > 0) parts.push(`${strategies(moved)} moved to it.`)
  if (kept > 0) parts.push(`${strategies(kept)} kept ${kept === 1 ? 'its version: its' : 'their versions: their'} own settings break a rule with it.`)
  return parts.join(' ')
}

interface VersionFormProps {
  template: AdminTemplate
  version: AdminTemplateVersion
  /** Called with the template as the server now has it, and the version to show. */
  onChanged: (next: AdminTemplate, show: number) => void
}

/** One version's values, editable: Save makes them a new version, and an older one can be made active again. */
function VersionForm({ template, version, onChanged }: VersionFormProps) {
  const fund = template.investsIn !== 'stockList'
  const tested = template.versions.find((v) => v.version === 1)
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(template.settings.map((s) => [s.key, String(version.defaults[s.key] ?? '')])),
  )
  const [close, setClose] = useState(String(version.closePct))
  const [assets, setAssets] = useState<AdminTemplateAsset[]>(version.assets)
  const [test, setTest] = useState<Record<string, string>>(() =>
    Object.fromEntries(DEFAULT_KEYS.map((k) => [k, version.test[k] == null ? '' : String(version.test[k])])),
  )
  // Index trend buys all in: no amount per trade, no trades a stock.
  const testKeys = template.testDefaults
    ? DEFAULT_KEYS.filter((k) => template.testDefaults!.amountPerTrade !== null || (k !== 'amountPerTrade' && k !== 'maxTrades'))
    : []
  const submit = useSubmit('Could not save. Try again.')
  const { busy, errors, message } = submit

  // Released after a success too: making a version active, or a save that changed nothing, keeps this form.
  const run = async (action: () => Promise<void>, check?: () => Record<string, string>) => {
    if (await submit.run(action, check)) submit.reset()
  }

  const save = (e: FormEvent) => {
    e.preventDefault()
    const defaults = Object.fromEntries(template.settings.map((s) => [s.key, numberOf(values[s.key] ?? '')]))
    const closePct = template.hasClosePct ? numberOf(close) : null
    // A blank test setting is the code's default; a word is stopped like a blank rule.
    const testValues: BacktestDefaults = Object.fromEntries(
      testKeys.flatMap((k) => ((test[k] ?? '').trim() === '' ? [] : [[k, numberOf(test[k] ?? '')]])),
    )
    // A blank or a word would reach the API as null: stop it here instead.
    const notNumbers = Object.fromEntries([
      ...Object.entries(defaults).filter(([, n]) => Number.isNaN(n)).map(([key]) => [`settings.${key}`, 'Type a number.']),
      ...(closePct !== null && Number.isNaN(closePct) ? [['closePct', 'Type a number.']] : []),
      ...Object.entries(testValues).filter(([, n]) => Number.isNaN(n)).map(([key]) => [`test.${key}`, 'Type a number.']),
      // Whole years only: the API's refusal of 2.5 has no field to show it under.
      ...(['years', 'periodYears', 'maxTrades'] as const)
        .filter((key) => testValues[key] !== undefined && !Number.isNaN(testValues[key]) && !Number.isInteger(testValues[key]))
        .map((key) => [`test.${key}`, 'Type a whole number.']),
    ])
    void run(async () => {
      const next = await api.saveAdminTemplateVersion(template.key, { defaults, assetIds: assets.map((a) => a.id), closePct, test: testValues })
      onChanged(next, next.versions.find((v) => v.active)?.version ?? version.version)
    }, () => notNumbers)
  }

  const activate = () =>
    void run(async () => {
      onChanged(await api.activateAdminTemplateVersion(template.key, version.version), version.version)
    })

  const add = (picked: { id: string; symbol: string; name: string }) => {
    const asset = { id: picked.id, symbol: picked.symbol, name: picked.name, active: true }
    setAssets((list) => (fund ? [asset] : list.some((a) => a.id === asset.id) ? list : [...list, asset]))
  }

  const v1 = (n: number | undefined) => (tested && n !== undefined ? `v1 ${formatRate(n)} · ` : '')

  return (
    <form className={styles.form} onSubmit={save}>
      {template.settings.length > 0 && (
        <fieldset className={styles.group}>
          <legend className="ui-strong">Defaults</legend>
          {template.settings.map((s) => (
            <TextField
              key={s.key}
              type="decimal"
              label={labelOf(s.sentence, s.value)}
              value={values[s.key] ?? ''}
              onChange={(text) => setValues((v) => ({ ...v, [s.key]: text }))}
              hint={`${v1(tested?.defaults[s.key])}${formatRate(s.min)} to ${formatRate(s.max)}, steps of ${formatRate(s.step)}`}
              error={errors[`settings.${s.key}`]}
            />
          ))}
          {errors.settings && <p className={styles.error} role="alert">{errors.settings}</p>}
        </fieldset>
      )}

      {template.hasClosePct && (
        <TextField
          type="decimal"
          label="Getting close: within _% of the buy rule"
          value={close}
          onChange={setClose}
          hint={`${v1(tested?.closePct)}the active version's applies to every strategy of this template, running ones too: the dashboard card (never for Bear markets) and the summary`}
          error={errors.closePct}
        />
      )}

      {template.testDefaults && (
        <fieldset className={styles.group}>
          <legend className="ui-strong">Backtest defaults</legend>
          <p className="caption">A test of this template. A strategy's test takes the years, period, fee and spread unless it saved its own, and keeps its own money. Blank: the code's.</p>
          <div className={styles.pair}>
            {testKeys.map((k) => (
              <TextField
                key={k}
                type="decimal"
                label={TEST_LABELS[k]}
                value={test[k] ?? ''}
                onChange={(text) => setTest((t) => ({ ...t, [k]: text }))}
                placeholder={String(template.testDefaults![k] ?? '')}
                error={errors[`test.${k}`]}
              />
            ))}
          </div>
          {errors.test && <p className={styles.error} role="alert">{errors.test}</p>}
        </fieldset>
      )}

      <fieldset className={styles.group}>
        <legend className="ui-strong">{fund ? 'Fund' : `Starter list · ${assets.length}`}</legend>
        <ul className={styles.assets}>
          {assets.map((a) => (
            <li key={a.id} className={styles.asset}>
              <span>
                <span className={styles.symbol}>{a.symbol}</span> {a.name}
                {!a.active && <span className={styles.hidden}> · hidden</span>}
              </span>
              {!fund && (
                <button
                  type="button"
                  className={styles.remove}
                  aria-label={`Remove ${a.name}`}
                  onClick={() => setAssets((list) => list.filter((x) => x.id !== a.id))}
                >
                  ×
                </button>
              )}
            </li>
          ))}
        </ul>
        <AssetPicker kind={fund ? 'fund' : 'stock'} onPick={add} />
        {errors.assetIds && <p className={styles.error} role="alert">{errors.assetIds}</p>}
      </fieldset>

      {message && <p className={styles.error} role="alert">{message.text}</p>}
      <div className={styles.actions}>
        <Button type="submit" variant="primary" disabled={busy}>
          Save as new version
        </Button>
        {!version.active && (
          <Button variant="outline" disabled={busy} onClick={activate}>
            Make v{version.version} active
          </Button>
        )}
      </div>
    </form>
  )
}

/** A template's card: the version picker, and the picked version's values. */
function TemplateCard({ template, onChanged }: { template: AdminTemplate; onChanged: (next: AdminTemplate) => void }) {
  const active = template.versions.find((v) => v.active) ?? template.versions[0]
  const [shown, setShown] = useState(active?.version ?? 1)
  const [note, setNote] = useState<string | null>(null)
  const version = template.versions.find((v) => v.version === shown) ?? active
  if (!version) return null

  const changed = (next: AdminTemplate, show: number) => {
    onChanged(next)
    setShown(show)
    setNote(followedNote(next, show))
  }

  return (
    <section className={`well ${styles.card}`} aria-labelledby={`template-${template.key}`}>
      <div className={styles.head}>
        <h2 id={`template-${template.key}`} className={styles.title}>
          {template.name}
        </h2>
        <span className={`ui-strong ${styles.state}`} data-retuned={active?.version !== 1}>
          v{active?.version} active
        </span>
      </div>
      <SelectField
        label="Version"
        value={String(version.version)}
        onChange={(v) => {
          setShown(Number(v))
          setNote(null)
        }}
        options={template.versions.map((v) => ({ value: String(v.version), label: versionLabel(v) }))}
      />
      {note && (
        <p className={styles.saved} role="status">
          {note}
        </p>
      )}
      {/* Keyed by version, so picking another one loads its values. */}
      <VersionForm key={`${version.version}-${template.versions.length}`} template={template} version={version} onChanged={changed} />
    </section>
  )
}

/**
 * Admin templates (/admin/templates): versions of what new strategies of each template start with: the defaults of Advanced
 * settings, the starter list or fund, "getting close" and the backtest defaults. Saving makes a new version; any version can be made
 * active again. Running strategies follow the active version, except the settings their users changed.
 */
export function AdminTemplates() {
  const state = useLoadable(adminCacheKeys.templates, api.getAdminTemplates)
  const tabsId = useId()
  // The template shown is in the address (?template=dip), so a reload or a shared link opens it; the first one otherwise.
  const [params, setParams] = useSearchParams()

  const changed = (next: AdminTemplate) => {
    // This tab's new-strategy screens keep templates until a deploy: load them again with the new active version.
    invalidate(templatesCacheKey)
    invalidate(templateCacheKey(next.key))
    // The save's answer replaces that template; the cards stay mounted, so unsaved edits on other templates are kept.
    update<AdminTemplate[]>(adminCacheKeys.templates, (templates) => templates.map((t) => (t.key === next.key ? next : t)))
  }

  return (
    <Screen top={<AdminTopBar />}>
      <PageHeader
        title="Templates"
        lead="What new strategies start with, by version. Saving makes a new version; any version can be made active again. Running strategies follow the active version, except settings their users changed."
      />
      <Loaded state={state} what="the templates" english>
        {(templates) => {
          const shown = templates.find((t) => t.key === params.get('template'))?.key ?? templates[0]?.key
          if (shown === undefined) return null
          return (
            <div className={styles.list}>
              <Tabs
                id={tabsId}
                label="Template"
                items={templates.map((t) => ({ key: t.key, label: t.name }))}
                selected={shown}
                onSelect={(key) =>
                  setParams(
                    (p) => {
                      p.set('template', key)
                      return p
                    },
                    { replace: true },
                  )
                }
              />
              {/* Every card stays mounted, the others hidden, so switching templates keeps unsaved edits. */}
              {templates.map((t) => (
                <div key={t.key} {...tabPanel(tabsId, t.key)} hidden={t.key !== shown}>
                  <TemplateCard template={t} onChanged={changed} />
                </div>
              ))}
            </div>
          )
        }}
      </Loaded>
    </Screen>
  )
}
