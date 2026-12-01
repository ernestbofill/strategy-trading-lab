import { useCallback, useEffect, useId, useMemo, useState } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'
import {
  api,
  InvalidValueError,
  type BacktestDefaults,
  type BacktestRequest,
  type BacktestRun,
  type BacktestTrade,
  type StrategyDetail,
  type TemplateDetail,
  type TemplateKey,
  type TestStocks,
} from '../../api'
import { Button, ButtonRow } from '../../components/Button'
import { DataTable, type DataTableColumn } from '../../components/DataTable'
import { SegmentedField, TextField } from '../../components/Field'
import { InfoTip } from '../../components/InfoTip'
import { Loaded } from '../../components/Loaded'
import { PageHeader } from '../../components/PageHeader'
import { Screen, TopBar } from '../../components/Screen'
import { Section } from '../../components/Section'
import { Tabs } from '../../components/Tabs'
import { TextAction } from '../../components/TextAction'
import { TwoLineChart } from '../../components/TwoLineChart'
import { useSubmit } from '../../components/useSubmit'
import { tabPanel } from '../../components/tabPanel'
import { exact, formatShares, localDateTime, money, signedPctOrDash } from '../../lib/format'
import { update, type Loadable } from '../../lib/useLoadable'
import { advancedPath } from '../new-strategy/paths'
import { changedSettings, settingValues } from '../new-strategy/settings'
import { useTemplate } from '../new-strategy/useTemplate'
import { strategySettingsPath } from '../dashboard/paths'
import { strategyCacheKey, useStrategy } from '../strategy/useStrategy'
import { ALL, chartSeries, DEFAULT_KEYS, gaps, lineRows, preset, sameDefaults, TEST_LABELS, tradesOf, type LineRow } from './backtestView'
import type { BacktestState } from './paths'
import styles from './BacktestPage.module.css'

/** The baselines' names and info tips (docs/backtest.md, *Screens*, B). */
const LINES: Record<LineRow['key'], { name: string; tip?: string }> = {
  strategy: { name: 'Your strategy' },
  index: {
    name: '1 S&P 500, monthly',
    tip: "Buys an S&P 500 fund with each month's money until the budget is used. Does the strategy beat the market?",
  },
  sameDays: {
    name: '2 Same days, same list',
    tip: 'Each time the strategy buys, the same amount goes into all the stocks in the list that day, split evenly. Does the strategy choose the right stocks?',
  },
  sameStocks: {
    name: '3 Same stocks, monthly',
    tip: "Buys all the stocks in the list with each month's money, split evenly. Does the timing matter? Compare it with 2: same stocks, other days.",
  },
}

const AT_WORK_TIP =
  'How much of the budget was invested, on average over the period\'s days. All of it spent on day one is 100%; all of it spent 2 years into a 4-year period is 50%. In brackets: the share of the budget used by the end.'

const GAP_TEXT = { market: 'vs 1  the market', choice: 'vs 2  the choice of stocks', timing: '2 vs 3  the timing' } as const

const pct = (n: number | null) => signedPctOrDash(n === null ? null : Math.round(n * 10) / 10)

/**
 * The Backtest page (/backtest, owner only; docs/backtest.md, *Screens* A and B): the test's settings, then the results by period
 * with the three baselines. Opened from a template's review, a strategy, its settings or a stock, each preset by the URL.
 */
export function BacktestPage() {
  const [search] = useSearchParams()
  const strategyId = search.get('strategy')
  return strategyId ? <ForStrategy id={strategyId} /> : <ForTemplate />
}

function ForStrategy({ id }: { id: string }) {
  const strategy = useStrategy(id)
  const template = useTemplate(strategy.status === 'ready' ? strategy.data.templateKey : undefined)
  return <Page template={template} strategy={strategy.status === 'ready' ? strategy.data : null} loading={strategy} />
}

function ForTemplate() {
  const [search] = useSearchParams()
  const template = useTemplate((search.get('template') ?? undefined) as TemplateKey | undefined)
  return <Page template={template} strategy={null} loading={template} />
}

function Page({ template, strategy, loading }: { template: Loadable<TemplateDetail>; strategy: StrategyDetail | null; loading: Loadable<unknown> }) {
  const [search] = useSearchParams()
  const up = search.get('from') ?? '/'
  return (
    <Screen top={<TopBar up={up} step="Backtest" />}>
      <Loaded state={loading.status !== 'ready' ? loading : template} what="the rules" english>
        {() => template.status === 'ready' && <Backtest template={template.data} strategy={strategy} />}
      </Loaded>
    </Screen>
  )
}

function Backtest({ template, strategy }: { template: TemplateDetail; strategy: StrategyDetail | null }) {
  const [search] = useSearchParams()
  const location = useLocation()
  const state = location.state as BacktestState | null
  const initial = useMemo(
    () => preset(template, strategy, search.get('stock'), state?.settings),
    // The preset is the page's opening test; later edits live in the form.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  )
  const [request, setRequest] = useState<BacktestRequest>(initial)
  // The strategy's saved test settings, as saved on this page since it opened.
  const [saved, setSaved] = useState(strategy?.backtestDefaults ?? null)
  const [run, setRun] = useState<BacktestRun | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  /** Runs a test; resolves to whether it ran, so a refused one leaves the form open on the field to fix. */
  const start = useCallback(async (test: BacktestRequest) => {
    setBusy(true)
    setError(null)
    try {
      setRun(await api.runBacktest(test))
      return true
    } catch (e) {
      setError(e instanceof InvalidValueError ? e.message : 'The backtest failed. Try again.')
      return false
    } finally {
      setBusy(false)
    }
  }, [])

  useEffect(() => void start(initial), [initial, start])

  const changed = Object.keys(changedSettings(template, settingValues(template, request.settings ?? {}))).length
  const rulesFrom = state?.settings ? 'the settings on screen' : strategy ? 'your saved settings' : 'the tested defaults'
  const editRules = strategy ? strategySettingsPath(strategy.id) : advancedPath(template.key)
  return (
    <>
      <PageHeader title="Backtest" lead={strategy ? `${template.name} · ${strategy.name}` : template.name} />
      <p className={styles.rules}>
        Rules: {rulesFrom}
        {changed > 0 && ` · ${changed} changed`}
        <Link to={editRules} className={styles.editRules}>
          Edit rules
        </Link>
      </p>
      <TestSettings
        template={template}
        strategy={strategy}
        request={request}
        run={run}
        busy={busy}
        // Reset keeps the entry point's stocks (one stock stays that stock) and its rules, with the strategy's saved test settings.
        reset={() => preset(template, strategy && { ...strategy, backtestDefaults: saved }, search.get('stock'), state?.settings)}
        saved={saved}
        onSaved={setSaved}
        onRun={(test) => {
          setRequest(test)
          return start(test)
        }}
      />
      {error && (
        <p className={styles.error} role="alert">
          {error}
        </p>
      )}
      {/* Keyed by the run: another test can have other periods, so the tab starts again. */}
      {run && <Results key={run.key} run={run} busy={busy} />}
      {!run && busy && <p className={styles.busy}>Running the backtest…</p>}
    </>
  )
}

/** The form's numbers as typed (a strategy's test settings, `DEFAULT_KEYS`): blank means the test default. */
type NumberKey = keyof BacktestDefaults
type Fields = Record<NumberKey, string> & { stocks: TestStocks; symbol: string; index: string }

/** The form for a request: its own values, else the last run's, so Edit opens on what ran. */
function fieldsOf(request: BacktestRequest, setup: BacktestRun['setup'] | undefined): Fields {
  const text = (key: NumberKey) => {
    const value = request[key] ?? setup?.[key]
    return value === undefined || value === null ? '' : String(value)
  }
  return {
    ...(Object.fromEntries(DEFAULT_KEYS.map((k) => [k, text(k)])) as Record<NumberKey, string>),
    stocks: request.stocks ?? 'draft',
    symbol: request.symbols?.[0] ?? '',
    index: request.index ?? setup?.index ?? 'SPY',
  }
}

const num = (s: string) => (s.trim() === '' ? undefined : Number(s.replace(',', '.')))

/** The form's numbers that aren't blank. */
const numbersOf = (fields: Fields): BacktestDefaults =>
  Object.fromEntries(DEFAULT_KEYS.flatMap((key) => (num(fields[key]) === undefined ? [] : [[key, num(fields[key])]])))

function TestSettings({ template, strategy, request, run, busy, reset, saved, onSaved, onRun }: {
  template: TemplateDetail
  strategy: StrategyDetail | null
  request: BacktestRequest
  run: BacktestRun | null
  busy: boolean
  reset: () => BacktestRequest
  saved: BacktestDefaults | null
  onSaved: (defaults: BacktestDefaults) => void
  onRun: (test: BacktestRequest) => Promise<boolean>
}) {
  const [fields, setFields] = useState<Fields | null>(null)
  const fund = template.investsIn !== 'stockList'
  const setup = run?.setup
  const currency = (setup?.currency ?? request.currency ?? 'EUR') as 'EUR' | 'USD' | 'GBP'
  const allIn = setup ? setup.amountPerTrade === null : template.defaults.budget.step === null
  const set = (patch: Partial<Fields>) => setFields((f) => (f ? { ...f, ...patch } : f))

  const stocksText = !setup
    ? '…'
    : fund
      ? `${setup.index}, one fund`
      : setup.stocks === 'draft'
        ? `Test draft · ${run.pools[0]?.stocks.length ?? 60} from the S&P 500`
        : setup.stocks === 'stock'
          ? `One stock · ${setup.symbols[0]}`
          : `This strategy's list · ${setup.symbols.length}`

  const submit = async () => {
    if (!fields) return
    const test: BacktestRequest = { templateKey: request.templateKey, settings: request.settings, currency: request.currency }
    Object.assign(test, numbersOf(fields))
    if (fund) test.index = fields.index.trim().toUpperCase() || undefined
    else {
      test.stocks = fields.stocks
      if (fields.stocks === 'stock') test.symbols = [fields.symbol.trim().toUpperCase()]
      if (fields.stocks === 'list') test.symbols = strategy?.stocks.map((s) => s.symbol)
    }
    // Closed once it ran, so the summary shows what ran; a refused run keeps the form for the fix.
    if (await onRun(test)) setFields(null)
  }

  const number = (key: NumberKey, hint?: string) => (
    <TextField label={TEST_LABELS[key]} type="decimal" value={fields![key]} onChange={(v) => set({ [key]: v })} placeholder="Default" hint={hint} />
  )

  return (
    <Section
      title="Test settings"
      aside={!fields && <Button variant="outline" onClick={() => setFields(fieldsOf(request, setup))}>Edit</Button>}
    >
      {!fields && setup && run && (
        <dl className={`well ${styles.summary}`}>
          <dt>Stocks</dt>
          <dd>{stocksText}</dd>
          <dt>Years</dt>
          <dd>
            {setup.years === setup.periodYears ? `The latest ${setup.years}` : `${setup.years}, in ${setup.periodYears}-year periods`}
          </dd>
          <dt>Money</dt>
          <dd>
            {money(setup.budget, currency)}
            {setup.amountPerTrade !== null ? ` · ${money(setup.amountPerTrade, currency)} per trade · ${setup.maxTrades} a stock` : ' · all in'}
            {setup.monthlyLimit < setup.budget && ` · at most ${money(setup.monthlyLimit, currency)} a month`}
          </dd>
          <dt>Costs</dt>
          <dd>
            {setup.feePct}% fee · {setup.spreadPct}% spread a trade
          </dd>
          <dt>Data</dt>
          <dd>
            {run.dataFrom.slice(0, 7)} to {run.dataTo.slice(0, 7)} · snapshot {run.snapshot}
          </dd>
        </dl>
      )}
      {fields && (
        <form
          className={styles.form}
          onSubmit={(e) => {
            e.preventDefault()
            void submit()
          }}
        >
          {!fund && (
            <SegmentedField<TestStocks>
              label="Stocks"
              value={fields.stocks}
              // Another pool has its own default years: the draft's 16, a list's or a stock's latest period.
              onChange={(stocks) => set({ stocks, years: '' })}
              options={[
                { value: 'draft', label: 'Test draft' },
                ...(strategy ? [{ value: 'list' as const, label: 'This list' }] : []),
                { value: 'stock', label: 'One stock' },
              ]}
            />
          )}
          {!fund && fields.stocks === 'stock' && (
            <TextField label="Stock" value={fields.symbol} onChange={(v) => set({ symbol: v })} autoCapitalize="characters" />
          )}
          {fund && <TextField label="Index fund" value={fields.index} onChange={(v) => set({ index: v })} autoCapitalize="characters" />}
          <div className={styles.pair}>
            {number('years')}
            {number('periodYears')}
          </div>
          <div className={styles.pair}>
            {number('budget')}
            {!allIn && number('amountPerTrade')}
          </div>
          <div className={styles.pair}>
            {!allIn && number('maxTrades')}
            {number('monthlyLimit', 'Unspent room carries over.')}
          </div>
          <div className={styles.pair}>
            {number('feePct')}
            {number('spreadPct')}
          </div>
          <ButtonRow>
            <Button variant="outline" onClick={() => setFields(fieldsOf(reset(), undefined))}>
              Reset to defaults
            </Button>
            {strategy && <SaveDefaults strategyId={strategy.id} defaults={defaultsOf(fields, saved, allIn)} saved={saved} onSaved={onSaved} />}
            <Button variant="primary" type="submit" disabled={busy}>
              {busy ? 'Running…' : 'Run backtest'}
            </Button>
          </ButtonRow>
        </form>
      )}
    </Section>
  )
}

/**
 * The form's numbers as a strategy's test settings to save. What its stocks mode sets for itself keeps the saved value: a list's or one
 * stock's years (the latest period, Edit fills them in) and one stock's budget (max trades × amount per trade). An all-in template has no
 * amount per trade nor trades, left out. A cleared field is null: the server takes the version's value for it (its budget's for money).
 */
function defaultsOf(fields: Fields, saved: BacktestDefaults | null, allIn: boolean): BacktestDefaults {
  const { years, budget, amountPerTrade, maxTrades, ...rest } = Object.fromEntries(DEFAULT_KEYS.map((key) => [key, num(fields[key]) ?? null])) as Record<NumberKey, number | null>
  return {
    ...rest,
    years: fields.stocks === 'draft' ? years : saved?.years ?? null,
    budget: fields.stocks === 'stock' ? saved?.budget ?? null : budget,
    ...(!allIn && { amountPerTrade, maxTrades }),
  } as BacktestDefaults
}

/** Saves the form's years, money and costs as the strategy's test defaults: what its backtest opens on and Reset goes back to. */
function SaveDefaults({ strategyId, defaults, saved, onSaved }: {
  strategyId: string
  defaults: BacktestDefaults
  saved: BacktestDefaults | null
  onSaved: (defaults: BacktestDefaults) => void
}) {
  const { busy, line, run, reset } = useSubmit("The defaults weren't saved. Try again.")
  const same = sameDefaults(defaults, saved)
  const save = async () => {
    // The server answers with what the backtest now opens on (what wasn't saved filled in), as the strategy page sends it.
    let stored: BacktestDefaults = defaults
    if (!(await run(async () => void (stored = await api.saveBacktestDefaults(strategyId, defaults))))) return
    reset()
    onSaved(stored)
    update<StrategyDetail>(strategyCacheKey(strategyId), (s) => ({ ...s, backtestDefaults: stored }))
  }
  return (
    <>
      <Button variant="outline" onClick={() => void save()} disabled={busy || same}>
        {busy ? 'Saving…' : same ? 'Saved as defaults' : 'Save as defaults'}
      </Button>
      {line && (
        <span className={styles.error} role="alert">
          {line.text}
        </span>
      )}
    </>
  )
}

function Results({ run, busy }: { run: BacktestRun; busy: boolean }) {
  const id = useId()
  const periods = run.result.periods
  const [tab, setTab] = useState(periods.length > 1 ? ALL : periods[0].period.label)
  const [showTrades, setShowTrades] = useState(false)
  const rows = lineRows(run, tab)
  const period = periods.find((p) => p.period.label === tab)
  const trades = tradesOf(run, tab)
  const currency = run.setup.currency as 'EUR' | 'USD' | 'GBP'
  const stocks = period ? period.stocks : periods[0].stocks

  return (
    <Section title="Results" aside={<span className={styles.ran}>ran {localDateTime(run.ranAt)}</span>}>
      <div data-busy={busy || undefined} className={styles.results}>
        {periods.length > 1 && (
          <Tabs
            id={id}
            label="Period"
            sharedPanel
            selected={tab}
            onSelect={setTab}
            items={[...periods.map((p) => ({ key: p.period.label, label: p.period.label })), { key: ALL, label: 'All' }]}
          />
        )}
        <div {...tabPanel(id, tab, true)}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th scope="col">
                  <span className="visually-hidden">Line</span>
                </th>
                <th scope="col">A year, average</th>
                <th scope="col">Worst year</th>
                <th scope="col" className={styles.tipCell}>
                  Budget at work <InfoTip label="Budget at work" text={AT_WORK_TIP} />
                </th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.key} data-strategy={r.key === 'strategy' || undefined}>
                  <th scope="row" className={styles.tipCell}>
                    {lineName(r.key, run)}
                    {LINES[r.key].tip && <InfoTip label={LINES[r.key].name} text={LINES[r.key].tip!} />}
                  </th>
                  <td>{pct(r.rate)}</td>
                  <td>{r.worst ? pct(r.worst.return * 100) : '–'}</td>
                  <td>
                    {Math.round(r.atWork)}% <span className={styles.used}>({Math.round(r.used)}% used)</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className={styles.caption}>
            {rows[0].trades} trades · {run.setup.stocks === 'draft' ? `test draft: ${stocks} stocks` : `${stocks} ${stocks === 1 ? 'stock' : 'stocks'}`}
            {tab === ALL && ` · average of ${periods.length} periods, each a fresh test`}
            {period?.period.partial && ' · runs to the last close'}
            {period && period.unpaid > 0 && ` · ${period.unpaid} signals the money couldn't pay`}
            {period && period.satOut.length > 0 && ` · sat out: ${period.satOut.join(', ')}`}
          </p>
          <p className={styles.caption}>Money-weighted returns (IRR) on the money invested: idle cash is left out.</p>
          {tab !== ALL && <ValueChart run={run} tab={tab} />}
          {gaps(rows).length > 0 && (
            <div className={styles.gaps}>
              <h3 className="ui-strong">What the gaps say</h3>
              <dl>
                {gaps(rows).map((g) => (
                  <div key={g.key}>
                    <dt>{GAP_TEXT[g.key]}</dt>
                    <dd>{pct(g.points).replace('%', '')} a year</dd>
                  </div>
                ))}
              </dl>
            </div>
          )}
          {trades.length > 0 && (
            <TextAction expanded={showTrades} onClick={() => setShowTrades((s) => !s)}>
              {showTrades ? 'Hide the trades' : `See the ${trades.length} trades`}
            </TextAction>
          )}
          {showTrades && <TradesTable trades={trades} currency={currency} />}
        </div>
      </div>
    </Section>
  )
}

/** A baseline's name: for one stock or one fund, baseline 3 is that stock, monthly. */
function lineName(key: LineRow['key'], run: BacktestRun) {
  if (key === 'sameStocks' && run.setup.stocks !== 'draft' && run.setup.symbols.length === 1) return `3 ${run.setup.symbols[0]}, monthly`
  return LINES[key].name
}

/** The value of the money invested, as a gain in % at each month's end: the strategy and baseline 1. */
function ValueChart({ run, tab }: { run: BacktestRun; tab: string }) {
  const series = chartSeries(run, tab)
  return <TwoLineChart first={series.strategy} second={series.index} labels={['strategy', 'S&P 500, monthly']} height={80} />
}

function TradesTable({ trades, currency }: { trades: BacktestTrade[]; currency: 'EUR' | 'USD' | 'GBP' }) {
  const columns: DataTableColumn<BacktestTrade>[] = [
    { id: 'date', header: 'Date', accessorFn: (t) => t.date, mono: true },
    { id: 'stock', header: 'Stock', accessorFn: (t) => t.symbol, mono: true },
    { id: 'side', header: 'Side', accessorFn: (t) => (t.side === 'buy' ? 'Buy' : 'Sell') },
    { id: 'trade', header: 'Trade', accessorFn: (t) => (t.stepNo === null ? '' : `${t.stepNo} of ${t.maxSteps}`), mono: true },
    { id: 'price', header: 'Price', accessorFn: (t) => t.price, cell: (t) => formatShares(t.price), mono: true, align: 'right' },
    { id: 'amount', header: 'Amount', accessorFn: (t) => t.amount, cell: (t) => exact(t.amount, currency), mono: true, align: 'right' },
    { id: 'costs', header: 'Costs', accessorFn: (t) => t.costs, cell: (t) => exact(t.costs, currency), mono: true, align: 'right' },
  ]
  return (
    <DataTable
      label="Trades"
      data={trades}
      getRowId={(t) => `${t.date}-${t.symbol}-${t.side}-${t.stepNo ?? 'x'}-${t.amount}`}
      columns={columns}
      filters={[{ columnId: 'side', label: 'Side', allLabel: 'Buys and sells', options: [{ value: 'Buy', label: 'Buys' }, { value: 'Sell', label: 'Sells' }] }]}
      searchLabel="Search the trades"
      initialSort={{ id: 'date' }}
      pageSize={20}
    />
  )
}
