import { useState } from "react";
import type {
  ExitSpec,
  FeatureSpec,
  FeatureTypeOut,
  ParamDef,
  StopSpec,
  StrategySpec,
  TemplateOut,
} from "../../api/schema";
import {
  argValue,
  COMPARE_OPS,
  type Condition,
  describeSpec,
  formatValues,
  freeName,
  newCondition,
  opLabel,
  operands,
  parseValues,
  unusedParams,
} from "../../utils/strategySpec";
import styles from "./LabPage.module.scss";

interface Props {
  spec: StrategySpec;
  onChange: (s: StrategySpec) => void;
  templates: TemplateOut[];
  types: FeatureTypeOut[];
  prices: string[];
  timeframes: string[];
}

const KINDS: Condition["op"][] = [...COMPARE_OPS, "rising", "falling", "all", "any", "not"];
const KIND_LABEL: Partial<Record<Condition["op"], string>> = {
  all: "all of",
  any: "any of",
  not: "not",
  rising: "rising",
  falling: "falling",
};

const kindLabel = (k: Condition["op"]) =>
  KIND_LABEL[k] ?? opLabel(k as (typeof COMPARE_OPS)[number]);

const text = (v: number | string | null | undefined) =>
  v === null || v === undefined ? "" : String(v);

/** A value box that keeps what is typed and reports it on blur. */
const Field: React.FC<{
  value: string;
  onCommit: (v: string) => void;
  label: string;
  wide?: boolean;
  list?: string;
}> = ({ value, onCommit, label, wide, list }) => {
  const [draft, setDraft] = useState<string | null>(null);
  return (
    <input
      className={`${styles.input} ${wide ? styles.wide : ""}`}
      aria-label={label}
      value={draft ?? value}
      list={list}
      onChange={(e) => setDraft(e.target.value)}
      onBlur={() => {
        if (draft !== null && draft !== value) onCommit(draft);
        setDraft(null);
      }}
      onKeyDown={(e) => {
        if (e.key === "Enter") (e.target as HTMLInputElement).blur();
      }}
    />
  );
};

const ConditionEditor: React.FC<{
  c: Condition;
  onChange: (c: Condition) => void;
  onRemove?: () => void;
  ops: string[];
  listId: string;
}> = ({ c, onChange, onRemove, ops, listId }) => {
  const a = ops[0] ?? "close";
  const b = ops[1] ?? a;
  const setKind = (k: Condition["op"]) => {
    if (k === c.op) return;
    if ("left" in c && (COMPARE_OPS as string[]).includes(k)) {
      onChange({ ...c, op: k as (typeof COMPARE_OPS)[number] });
      return;
    }
    onChange(newCondition(k, "left" in c ? text(c.left) : a, "right" in c ? text(c.right) : b));
  };
  return (
    <div className={styles.cond}>
      <div className={styles.condRow}>
        {"left" in c && (
          <Field
            label="left operand"
            value={text(c.left)}
            list={listId}
            onCommit={(v) => onChange({ ...c, left: argValue(v) })}
          />
        )}
        {"arg" in c && (
          <Field
            label="series"
            value={text(c.arg)}
            list={listId}
            onCommit={(v) => onChange({ ...c, arg: argValue(v) })}
          />
        )}
        <select
          className={styles.select}
          aria-label="condition"
          value={c.op}
          onChange={(e) => setKind(e.target.value as Condition["op"])}
        >
          {KINDS.map((k) => (
            <option key={k} value={k}>
              {kindLabel(k)}
            </option>
          ))}
        </select>
        {"right" in c && (
          <Field
            label="right operand"
            value={text(c.right)}
            list={listId}
            onCommit={(v) => onChange({ ...c, right: argValue(v) })}
          />
        )}
        {"arg" in c && (
          <>
            <span className={styles.mute}>over</span>
            <Field
              label="bars"
              value={text(c.bars ?? 1)}
              onCommit={(v) => onChange({ ...c, bars: argValue(v) })}
            />
            <span className={styles.mute}>bars</span>
          </>
        )}
        {onRemove && (
          <button type="button" className={styles.x} aria-label="remove" onClick={onRemove}>
            ×
          </button>
        )}
      </div>
      {(c.op === "all" || c.op === "any") && (
        <div className={styles.nest}>
          {c.of.map((x, k) => (
            <ConditionEditor
              key={k}
              c={x}
              ops={ops}
              listId={listId}
              onChange={(n) => onChange({ ...c, of: c.of.map((y, j) => (j === k ? n : y)) })}
              onRemove={() => onChange({ ...c, of: c.of.filter((_, j) => j !== k) })}
            />
          ))}
          <button
            type="button"
            className={styles.link}
            onClick={() => onChange({ ...c, of: [...c.of, newCondition("gt", a, b)] })}
          >
            + condition
          </button>
        </div>
      )}
      {c.op === "not" && (
        <div className={styles.nest}>
          <ConditionEditor
            c={c.cond}
            ops={ops}
            listId={listId}
            onChange={(n) => onChange({ ...c, cond: n })}
          />
        </div>
      )}
    </div>
  );
};

const Optional: React.FC<{
  label: string;
  c: Condition | null | undefined;
  onChange: (c: Condition | null) => void;
  ops: string[];
  listId: string;
}> = ({ label, c, onChange, ops, listId }) => (
  <div className={styles.slot}>
    <span className={styles.lbl}>{label}</span>
    {c ? (
      <ConditionEditor
        c={c}
        ops={ops}
        listId={listId}
        onChange={onChange}
        onRemove={() => onChange(null)}
      />
    ) : (
      <button
        type="button"
        className={styles.link}
        onClick={() => onChange(newCondition("gt", ops[0] ?? "close", ops[1] ?? "close"))}
      >
        + add
      </button>
    )}
  </div>
);

const Params: React.FC<{ spec: StrategySpec; onChange: (s: StrategySpec) => void }> = ({
  spec,
  onChange,
}) => {
  const params = spec.params ?? {};
  const unused = new Set(unusedParams(spec));
  const set = (p: Record<string, ParamDef>) => onChange({ ...spec, params: p });
  const rename = (old: string, name: string) => {
    const n = name.trim();
    if (!n || n === old || n in params) return;
    set(Object.fromEntries(Object.entries(params).map(([k, v]) => [k === old ? n : k, v])));
  };
  return (
    <div className={styles.block}>
      <div className={styles.blockHead}>
        <span className={styles.lbl}>Parameters</span>
        <span className={styles.hint}>use as $name in any box · pairs as 9/21</span>
      </div>
      {Object.entries(params).map(([name, p]) => (
        <div key={name} className={styles.row}>
          <Field label="parameter name" value={name} onCommit={(v) => rename(name, v)} />
          {p.range ? (
            <span className={`${styles.num} ${styles.mute}`}>
              {p.range.min}…{p.range.max} step {p.range.step}
            </span>
          ) : (
            <Field
              wide
              label={`values of ${name}`}
              value={formatValues(p.values ?? [])}
              onCommit={(v) => set({ ...params, [name]: { ...p, values: parseValues(v) } })}
            />
          )}
          {unused.has(name) && <span className={styles.warn}>unused</span>}
          <button
            type="button"
            className={styles.x}
            aria-label={`remove ${name}`}
            onClick={() =>
              set(Object.fromEntries(Object.entries(params).filter(([k]) => k !== name)))
            }
          >
            ×
          </button>
        </div>
      ))}
      <button
        type="button"
        className={styles.link}
        onClick={() =>
          set({ ...params, [freeName("p", Object.keys(params))]: { values: [10, 20] } })
        }
      >
        + parameter
      </button>
      {(spec.constraints ?? []).length > 0 && (
        <p className={styles.hint}>Only where {(spec.constraints ?? []).join(" and ")}.</p>
      )}
    </div>
  );
};

const Features: React.FC<Props> = ({ spec, onChange, types, timeframes }) => {
  const feats = spec.features;
  const set = (f: Record<string, FeatureSpec>) => onChange({ ...spec, features: f });
  const put = (name: string, f: FeatureSpec) => set({ ...feats, [name]: f });
  return (
    <div className={styles.block}>
      <div className={styles.blockHead}>
        <span className={styles.lbl}>Features</span>
        <span className={styles.hint}>computed once per set of arguments</span>
      </div>
      {Object.entries(feats).map(([name, f]) => {
        const t = types.find((x) => x.type === f.type);
        return (
          <div key={name} className={styles.row}>
            <b className={styles.fname}>{name}</b>
            <select
              className={styles.select}
              aria-label={`${name} type`}
              value={f.type}
              onChange={(e) => put(name, { type: e.target.value, args: {}, on: f.on })}
            >
              {types.map((x) => (
                <option key={x.type} value={x.type}>
                  {x.label}
                </option>
              ))}
            </select>
            {(t?.args ?? []).map((a) => (
              <label key={a.name} className={styles.arg}>
                <span>{a.name}</span>
                <Field
                  label={`${name} ${a.name}`}
                  value={text(f.args?.[a.name] ?? a.default)}
                  onCommit={(v) => put(name, { ...f, args: { ...f.args, [a.name]: argValue(v) } })}
                />
              </label>
            ))}
            <select
              className={styles.select}
              aria-label={`${name} timeframe`}
              value={f.on ?? ""}
              onChange={(e) => put(name, { ...f, on: e.target.value || null })}
            >
              <option value="">chart tf</option>
              {timeframes.map((tf) => (
                <option key={tf} value={tf}>
                  on {tf}
                </option>
              ))}
            </select>
            <button
              type="button"
              className={styles.x}
              aria-label={`remove ${name}`}
              onClick={() =>
                set(Object.fromEntries(Object.entries(feats).filter(([k]) => k !== name)))
              }
            >
              ×
            </button>
          </div>
        );
      })}
      <button
        type="button"
        className={styles.link}
        onClick={() =>
          put(freeName("ema", Object.keys(feats)), { type: "ema", args: { length: 50 } })
        }
      >
        + feature
      </button>
    </div>
  );
};

const Exits: React.FC<{
  spec: StrategySpec;
  onChange: (s: StrategySpec) => void;
  ops: string[];
  listId: string;
}> = ({ spec, onChange, ops, listId }) => {
  const x: ExitSpec = spec.exits ?? {};
  const stop: StopSpec = x.stop ?? {};
  const set = (n: ExitSpec) => onChange({ ...spec, exits: n });
  const opt = (v: string) => (v.trim() === "" || v.trim() === "none" ? null : argValue(v));
  return (
    <div className={styles.block}>
      <span className={styles.lbl}>Exits</span>
      <div className={styles.row}>
        <label className={styles.arg}>
          <span>stop</span>
          <Field
            label="stop model"
            value={stop.kind ?? "ref"}
            list="lab-stops"
            onCommit={(v) => set({ ...x, stop: { ...stop, kind: v.trim() } })}
          />
        </label>
        <label className={styles.arg}>
          <span>× ATR</span>
          <Field
            label="stop multiplier"
            value={text(stop.mult ?? 2)}
            onCommit={(v) => set({ ...x, stop: { ...stop, mult: argValue(v) } })}
          />
        </label>
        <label className={styles.arg}>
          <span>target R</span>
          <Field
            label="target"
            value={text(x.target_r ?? "none")}
            onCommit={(v) => set({ ...x, target_r: opt(v) })}
          />
        </label>
        <label className={styles.arg}>
          <span>max bars</span>
          <Field
            label="time stop"
            value={text(x.time_bars ?? "none")}
            onCommit={(v) => set({ ...x, time_bars: opt(v) })}
          />
        </label>
        <label className={styles.check}>
          <input
            type="checkbox"
            checked={x.invalidation ?? true}
            onChange={(e) => set({ ...x, invalidation: e.target.checked })}
          />
          close back through the level
        </label>
      </div>
      <Optional
        label="exit when"
        c={x.exit_when}
        ops={ops}
        listId={listId}
        onChange={(c) => set({ ...x, exit_when: c })}
      />
      <datalist id="lab-stops">
        {["ref", "atr", "trail", "none"].map((k) => (
          <option key={k} value={k} />
        ))}
      </datalist>
    </div>
  );
};

/** The rule builder: a spec as editable rows, or as JSON; the engine validates it. */
const Builder: React.FC<Props> = (props) => {
  const { spec, onChange, templates, types, prices, timeframes } = props;
  const [json, setJson] = useState<string | null>(null);
  const [jsonError, setJsonError] = useState<string | null>(null);
  const ops = operands(spec, types, prices);
  const opsLevel = operands(spec, types, prices, true);
  const e = spec.entry;
  const setEntry = (n: Partial<StrategySpec["entry"]>) =>
    onChange({ ...spec, entry: { ...e, ...n } });

  return (
    <section className={`${styles.card} ${styles.feature}`} aria-labelledby="lab-builder">
      <div className={styles.cardHead}>
        <h2 id="lab-builder">Strategy</h2>
        <select
          className={styles.select}
          aria-label="start from a template"
          value={templates.some((t) => t.id === spec.id) ? spec.id : ""}
          onChange={(ev) => {
            const t = templates.find((x) => x.id === ev.target.value);
            if (t) {
              onChange(t.spec as unknown as StrategySpec);
              setJson(null);
            }
          }}
        >
          <option value="" disabled>
            template…
          </option>
          {templates.map((t) => (
            <option key={t.id} value={t.id}>
              {t.name}
            </option>
          ))}
        </select>
        <button
          type="button"
          className={styles.btn}
          aria-pressed={json !== null}
          onClick={() => {
            setJsonError(null);
            setJson(json === null ? JSON.stringify(spec, null, 2) : null);
          }}
        >
          {json === null ? "JSON" : "Rows"}
        </button>
      </div>
      <p className={styles.sentence}>{describeSpec(spec)}</p>
      <datalist id="lab-ops">
        {opsLevel.map((o) => (
          <option key={o} value={o} />
        ))}
      </datalist>
      {json !== null ? (
        <div className={styles.block}>
          <textarea
            className={styles.json}
            aria-label="spec as JSON"
            spellCheck={false}
            value={json}
            onChange={(ev) => setJson(ev.target.value)}
            onBlur={() => {
              try {
                onChange(JSON.parse(json) as StrategySpec);
                setJsonError(null);
              } catch (err) {
                setJsonError(err instanceof Error ? err.message : "not JSON");
              }
            }}
          />
          {jsonError && <p className={styles.down}>{jsonError}</p>}
        </div>
      ) : (
        <>
          <div className={styles.row}>
            <label className={styles.arg}>
              <span>name</span>
              <Field
                wide
                label="strategy name"
                value={spec.name}
                onCommit={(v) => onChange({ ...spec, name: v })}
              />
            </label>
            <label className={styles.arg}>
              <span>timeframe</span>
              <Field
                label="timeframe"
                value={spec.timeframe}
                list="lab-tfs"
                onCommit={(v) => onChange({ ...spec, timeframe: v.trim() })}
              />
            </label>
            <select
              className={styles.select}
              aria-label="sides"
              value={spec.sides ?? "both"}
              onChange={(ev) =>
                onChange({ ...spec, sides: ev.target.value as StrategySpec["sides"] })
              }
            >
              <option value="both">long + short</option>
              <option value="long">long only</option>
              <option value="short">short only</option>
            </select>
            <datalist id="lab-tfs">
              {timeframes.map((tf) => (
                <option key={tf} value={tf} />
              ))}
            </datalist>
          </div>
          <Params spec={spec} onChange={onChange} />
          <Features {...props} />
          <div className={styles.block}>
            <span className={styles.lbl}>Entry</span>
            <div className={styles.slot}>
              <span className={styles.lbl}>when</span>
              <ConditionEditor
                c={e.trigger}
                ops={ops}
                listId="lab-ops"
                onChange={(c) => setEntry({ trigger: c })}
              />
            </div>
            <Optional
              label="then within the window"
              c={e.confirm}
              ops={opsLevel}
              listId="lab-ops"
              onChange={(c) => setEntry({ confirm: c })}
            />
            <Optional
              label="unless first"
              c={e.cancel}
              ops={ops}
              listId="lab-ops"
              onChange={(c) => setEntry({ cancel: c })}
            />
            <div className={styles.row}>
              <label className={styles.arg}>
                <span>window</span>
                <Field
                  label="window"
                  value={text(e.window ?? 10)}
                  onCommit={(v) => setEntry({ window: argValue(v) })}
                />
              </label>
              <label className={styles.arg}>
                <span>level</span>
                <Field
                  label="entry level"
                  value={text(e.level ?? "")}
                  list="lab-levels"
                  onCommit={(v) => setEntry({ level: v.trim() === "" ? null : argValue(v) })}
                />
              </label>
              <datalist id="lab-levels">
                {["cross", ...ops].map((o) => (
                  <option key={o} value={o} />
                ))}
              </datalist>
            </div>
          </div>
          <Exits spec={spec} onChange={onChange} ops={ops} listId="lab-ops" />
        </>
      )}
    </section>
  );
};

export default Builder;
