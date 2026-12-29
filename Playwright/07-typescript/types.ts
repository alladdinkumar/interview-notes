// check: node
// @@ types
type Status = 'new' | 'paid' | 'sent';                          // only these three words
interface Order { id: number; status: Status; note?: string }   // note may be missing

function isOrder(x: unknown): x is Order {                      // a real check at run time
  return typeof x === 'object' && x !== null && typeof (x as Order).id === 'number'
    && ['new', 'paid', 'sent'].includes((x as Order).status);
}

function first<T>(items: readonly T[], fits: (x: T) => boolean): T | undefined {   // generic
  for (const x of items) if (fits(x)) return x;
  return undefined;
}

function label(s: Status): string {
  switch (s) {
    case 'new': return 'New';
    case 'paid': return 'Paid';
    case 'sent': return 'On its way';
    default: { const never: never = s; return never; }          // compile error if a case is missing
  }
}

type Draft = Partial<Omit<Order, 'id'>>;                        // built from another type
// @@ end

const data: unknown = JSON.parse('[{"id":1,"status":"paid"},{"id":"2","status":"lost"}]');
const orders = (data as unknown[]).filter(isOrder);
const found = first(orders, o => o.status === 'paid');
const draft: Draft = { note: 'gift' };
if (orders.length !== 1 || label(found!.status) !== 'Paid' || (found?.note ?? draft.note) !== 'gift') throw new Error('wrong');
