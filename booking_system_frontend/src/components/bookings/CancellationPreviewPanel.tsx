import type { ReactNode } from 'react';
import { Check, CircleX, Ticket, Undo2 } from 'lucide-react';
import type { CancellationPreview, CancellationTier } from '../../types';
import { formatCurrency } from '../../utils/formatters';

interface CancellationPreviewPanelProps {
  preview: CancellationPreview;
}

const TIER_BADGE_CLASS: Record<CancellationTier, string> = {
  full_refund: 'border-alien-green/40 bg-alien-green/10 text-alien-green',
  partial_refund: 'border-solar-orange/40 bg-solar-orange/10 text-solar-orange',
  minimal_credit: 'border-nebula-pink/40 bg-nebula-pink/10 text-nebula-pink',
  forfeit: 'border-nebula-pink/40 bg-nebula-pink/10 text-nebula-pink',
};

const Row = ({
  icon,
  label,
  amount,
  swatch,
}: {
  icon: ReactNode;
  label: string;
  amount: number;
  swatch: string;
}) => (
  <div className="flex items-center justify-between gap-3 text-sm">
    <span className="flex items-center gap-2 text-star-white/70">
      <span className={swatch} aria-hidden>
        {icon}
      </span>
      {label}
    </span>
    <span className="font-mono tabular-nums text-star-white">{formatCurrency(amount)}</span>
  </div>
);

/** The refund / fee / credit breakdown shown in the cancel dialog before the traveller confirms. */
export const CancellationPreviewPanel = ({ preview }: CancellationPreviewPanelProps) => {
  const total = preview.price_paid;
  const percent = (amount: number) => (total > 0 ? (amount / total) * 100 : 0);

  const bands = [
    { key: 'refund', amount: preview.refund_amount, className: 'bg-alien-green', label: 'Refund' },
    { key: 'fee', amount: preview.fee_amount, className: 'bg-nebula-pink', label: 'Fee' },
    { key: 'credit', amount: preview.credit_amount, className: 'bg-cosmic-purple', label: 'Travel credit' },
    { key: 'forfeited', amount: preview.forfeited_amount, className: 'bg-star-white/20', label: 'Not returned' },
  ].filter((band) => band.amount > 0);

  return (
    <div className="space-y-4 rounded-lg border border-white/10 bg-white/[0.03] p-4" data-testid="cancellation-preview">
      <span
        className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium uppercase tracking-[0.16em] ${TIER_BADGE_CLASS[preview.tier]}`}
      >
        {preview.tier === 'full_refund' && <Check size={12} aria-hidden />}
        {preview.tier_label}
      </span>

      <p className="text-sm text-star-white/70">{preview.policy_text}</p>

      <div
        className="flex h-2 w-full overflow-hidden rounded-full bg-white/10"
        role="img"
        aria-label={`Of ${formatCurrency(total)} paid: ${bands
          .map((band) => `${band.label} ${formatCurrency(band.amount)}`)
          .join(', ')}`}
      >
        {bands.map((band) => (
          <span key={band.key} className={band.className} style={{ width: `${percent(band.amount)}%` }} />
        ))}
      </div>

      <div className="space-y-2">
        <Row
          icon={<Undo2 size={15} />}
          label="Refund"
          amount={preview.refund_amount}
          swatch="text-alien-green"
        />
        <Row
          icon={<CircleX size={15} />}
          label="Cancellation fee"
          amount={preview.fee_amount}
          swatch="text-nebula-pink"
        />
        <Row
          icon={<Ticket size={15} />}
          label="Travel credit"
          amount={preview.credit_amount}
          swatch="text-cosmic-purple"
        />
      </div>

      <div className="flex items-center justify-between gap-3 border-t border-white/10 pt-3">
        <span className="text-sm font-medium text-star-white">You&apos;ll receive back</span>
        <span className="font-mono text-base font-semibold tabular-nums text-star-white">
          {formatCurrency(preview.refund_amount)}
        </span>
      </div>
      {preview.credit_amount > 0 && (
        <p className="-mt-2 text-right text-xs text-star-white/50">
          plus {formatCurrency(preview.credit_amount)} in travel credit
        </p>
      )}
    </div>
  );
};
