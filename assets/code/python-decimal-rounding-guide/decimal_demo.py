"""Decimal input and rounding examples. Python 3.10+; no external packages."""
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP, localcontext


def main():
    with localcontext() as ctx:
        ctx.prec = 28
        ctx.rounding = ROUND_HALF_EVEN
        cent = Decimal('0.01')
        print('float round:', round(2.675, 2))
        print('from float:', Decimal(2.675))
        exact = Decimal('2.675').quantize(cent, rounding=ROUND_HALF_UP)
        print('from string HALF_UP:', exact)
        assert exact == Decimal('2.68')

        for text in ('2.665', '-2.665'):
            value = Decimal(text)
            up = value.quantize(cent, rounding=ROUND_HALF_UP)
            even = value.quantize(cent, rounding=ROUND_HALF_EVEN)
            print(f'{text}: HALF_UP={up}, HALF_EVEN={even}')
        assert Decimal('-2.665').quantize(cent, rounding=ROUND_HALF_UP) == Decimal('-2.67')
        assert Decimal('2.665').quantize(cent, rounding=ROUND_HALF_EVEN) == Decimal('2.66')

        items = [Decimal('0.045')] * 3
        per_item = sum((x.quantize(cent, rounding=ROUND_HALF_UP) for x in items), Decimal('0'))
        raw_total = sum(items, Decimal('0'))
        total_once = raw_total.quantize(cent, rounding=ROUND_HALF_UP)
        print('raw total:', raw_total)
        print('round each then sum:', per_item)
        print('sum then round:', total_once)
        assert per_item == Decimal('0.15')
        assert total_once == Decimal('0.14')

        exponent_only = Decimal('1.03').quantize(Decimal('0.05'), rounding=ROUND_HALF_UP)
        print('quantize 0.05:', exponent_only)
        assert exponent_only == Decimal('1.03')

        with localcontext() as small:
            small.prec = 4
            print('precision 4, 1/7:', Decimal('1') / Decimal('7'))


if __name__ == '__main__':
    main()
