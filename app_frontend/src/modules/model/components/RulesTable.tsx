import React from 'react'
import type { Rule, RuleActivation } from '../../ranking/types/types'
import { ACCENT, CRITERION_LABELS, TERM_LABELS, fmt } from '../../../shared/viz/palette'

interface Props {
  rules: Rule[]
  activations?: RuleActivation[]
}

export function ruleText(rule: Rule) {
  const parts = rule.conditions.map(
    (c) =>
      `zgodność ${CRITERION_LABELS[c.criterion]} jest ${c.terms.map((t) => TERM_LABELS[t]).join(' lub ')}`,
  )
  return {
    premise: parts.join(' ORAZ '),
    conclusion: `dopasowanie jest ${TERM_LABELS[rule.output]}`,
  }
}

export const RulesTable: React.FC<Props> = ({ rules, activations }) => {
  const strength = Object.fromEntries((activations ?? []).map((a) => [a.rule_id, a.strength]))
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="border-b border-gray-200 text-left text-xs uppercase tracking-wide text-gray-500">
          <th className="py-2 pr-2 font-medium">Reguła</th>
          <th className="py-2 pr-2 font-medium">JEŚLI … TO …</th>
          {activations && <th className="w-40 py-2 font-medium">Siła aktywacji</th>}
        </tr>
      </thead>
      <tbody className="divide-y divide-gray-100">
        {rules.map((rule) => {
          const s = strength[rule.id] ?? 0
          const { premise, conclusion } = ruleText(rule)
          const inactive = activations && s === 0
          return (
            <tr key={rule.id} className={inactive ? 'text-gray-400' : 'text-gray-800'}>
              <td className="py-2 pr-2 align-top font-mono text-xs">{rule.id}</td>
              <td className="py-2 pr-2">
                <span className="text-gray-500">JEŚLI</span> {premise}{' '}
                <span className="text-gray-500">TO</span>{' '}
                <b className="font-semibold">{conclusion}</b>
              </td>
              {activations && (
                <td className="py-2 align-middle">
                  <div className="flex items-center gap-2">
                    <div className="h-2 flex-1 rounded-full bg-gray-100">
                      {s > 0 && (
                        <div
                          className="h-2 rounded-full"
                          style={{ width: `${s * 100}%`, backgroundColor: ACCENT }}
                        />
                      )}
                    </div>
                    <span className="w-9 text-right text-xs tabular-nums">{fmt(s)}</span>
                  </div>
                </td>
              )}
            </tr>
          )
        })}
      </tbody>
    </table>
  )
}
