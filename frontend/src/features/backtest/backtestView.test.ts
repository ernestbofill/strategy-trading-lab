import { describe, expect, it } from 'vitest'
import type { AllLine, BacktestPeriodResult, BacktestRun, LineResult, StrategyDetail, TemplateDetail } from '../../api'
import { ALL, gaps, lineRows, preset, sameDefaults } from './backtestView'

const line = (rate: number): LineResult => ({ rate, years: [], budgetAtWork: 0.5, trades: 3, invested: 100, endValue: 110, values: [], worst: { year: 2024, return: -0.1 } })
const all = (rate: number): AllLine => ({ rate, worst: { year: 2022, return: -0.2 }, budgetAtWork: 0.6, trades: 9 })

const period = (label: string, sameDays: LineResult | null): BacktestPeriodResult => ({
  period: { firstYear: 2023, lastYear: 2026, start: '2023-01-01', end: '2026-11-25', warmUpStart: '2021-10-01', partial: true, label },
  stocks: 60,
  strategy: line(0.116),
  index: line(0.091),
  sameDays,
  sameStocks: line(0.098),
  trades: [],
  unpaid: 0,
  satOut: [],
})

const run = (sameDays: boolean) =>
  ({
    setup: { budget: 200 },
    result: {
      periods: [period('2023–26', sameDays ? line(0.099) : null)],
      strategy: all(0.12),
      index: all(0.1),
      sameDays: sameDays ? all(0.11) : null,
      sameStocks: all(0.105),
    },
  }) as BacktestRun

describe('the backtest results', () => {
  it('reads a period as percentages, with what the gaps say', () => {
    const rows = lineRows(run(true), '2023–26')
    expect(rows.map((r) => r.key)).toEqual(['strategy', 'index', 'sameDays', 'sameStocks'])
    expect(rows[0].rate).toBeCloseTo(11.6)
    expect(rows[0].atWork).toBe(50)
    expect(rows[0].used).toBe(50)
    expect(gaps(rows).map((g) => [g.key, Math.round(g.points * 10) / 10])).toEqual([
      ['market', 2.5],
      ['choice', 1.7],
      ['timing', 0.1],
    ])
  })

  it('leaves out baseline 2 and its gaps for one stock or one fund, and reads All from the combined lines', () => {
    const rows = lineRows(run(false), ALL)
    expect(rows.map((r) => r.key)).toEqual(['strategy', 'index', 'sameStocks'])
    expect(rows[0].trades).toBe(9)
    expect(gaps(rows).map((g) => g.key)).toEqual(['market'])
  })
})

describe('the opening test', () => {
  const strategy = (symbol: string) =>
    ({ settings: {}, currency: 'USD', budget: { amount: 500, step: null, maxSteps: null }, stocks: [{ symbol, status: 'holding' }] }) as unknown as StrategyDetail

  it("tests a fund strategy's own fund, and one stock of a stock template", () => {
    const trend = { key: 'trend', investsIn: 'indexFund' } as TemplateDetail
    expect(preset(trend, strategy('IWDA.L'), null, undefined)).toMatchObject({ index: 'IWDA.L', budget: 500, monthlyLimit: 500, currency: 'USD' })
    const dip = { key: 'dip', investsIn: 'stockList' } as TemplateDetail
    const test = preset(dip, null, 'NVDA', undefined)
    expect(test).toMatchObject({ stocks: 'stock', symbols: ['NVDA'] })
    expect(test.index).toBeUndefined()
  })

  it("opens on a strategy's saved test settings; one stock keeps its own years and budget", () => {
    const dip = { key: 'dip', investsIn: 'stockList' } as TemplateDetail
    const saved = { ...strategy('NVDA'), backtestDefaults: { years: 8, periodYears: 4, budget: 2000, feePct: null } } as unknown as StrategyDetail
    const test = preset(dip, saved, null, undefined)
    expect(test).toMatchObject({ years: 8, periodYears: 4, budget: 2000 })
    expect(test).not.toHaveProperty('feePct')
    expect(test).not.toHaveProperty('stocks')
    const stock = preset(dip, saved, 'AAPL', undefined)
    expect(stock).toMatchObject({ stocks: 'stock', periodYears: 4 })
    expect(stock).not.toHaveProperty('years')
    expect(stock).not.toHaveProperty('budget')
  })

  it('compares saved settings as the server sends them back', () => {
    const defaults = { years: 16, periodYears: 4, budget: 500, feePct: 0.1 }
    expect(sameDefaults(defaults, { ...defaults, spreadPct: null } as never)).toBe(true)
    // Resolved, every field filled in: what the form leaves out (a list's years) isn't compared.
    expect(sameDefaults({ periodYears: 4, feePct: 0.1 }, { ...defaults, spreadPct: 0.1 })).toBe(true)
    // A cleared field is a change: saving it goes back to the template's value.
    expect(sameDefaults({ periodYears: 4, feePct: null } as never, { ...defaults, feePct: 0.5 })).toBe(false)
    expect(sameDefaults(defaults, { ...defaults, years: 8 })).toBe(false)
    expect(sameDefaults(defaults, null)).toBe(false)
  })
})
