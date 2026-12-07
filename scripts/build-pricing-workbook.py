# Builds docs/Pricing-Strategy-Workbook.xlsx: every pricing input with its source, and every
# calculation on the Pricing Strategy page as a live Excel formula over named inputs.
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.comments import Comment

REPO = '/Users/connorshibley/code/around-site'
P = json.load(open(f'{REPO}/src/data/pricing.json'))
URL = {k: v['url'] for k, v in P['sources'].items()}
CHECKED = 'Rechecked Dec 7, 2026'

F = 'Arial'
BLUE, BLACK, GREEN = Font(name=F, color='0000FF'), Font(name=F), Font(name=F, color='008000')
BOLD = Font(name=F, bold=True)
HEAD = Font(name=F, bold=True, color='FFFFFF')
HFILL = PatternFill('solid', fgColor='5A2A20')
KEYFILL = PatternFill('solid', fgColor='FFFF00')
TITLE = Font(name=F, bold=True, size=14)
WRAP = Alignment(wrap_text=True, vertical='top')
THIN = Border(bottom=Side(style='thin', color='DDDDDD'))
USD, USD0, PCT, PCT0, NUM, NUM1, NUM2 = '$#,##0.00', '$#,##0', '0.0%', '0%', '#,##0', '#,##0.0', '0.00'

wb = Workbook()

def sheet(title, heading, intro, cols, widths):
    ws = wb.create_sheet(title)
    ws['A1'] = heading; ws['A1'].font = TITLE
    ws['A2'] = intro; ws['A2'].font = Font(name=F, italic=True, color='555555')
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        cell = ws.cell(row=4, column=i, value=c); cell.font = HEAD; cell.fill = HFILL; cell.alignment = WRAP
        ws.column_dimensions[cell.column_letter].width = w
    ws.freeze_panes = 'A5'
    return ws

def put(ws, r, values, fonts=None, fmt=None, fmt_col=2, key=False):
    for i, v in enumerate(values, 1):
        c = ws.cell(row=r, column=i, value=v)
        c.font = (fonts or {}).get(i, BLACK); c.alignment = WRAP; c.border = THIN
    if fmt: ws.cell(row=r, column=fmt_col).number_format = fmt
    if key: ws.cell(row=r, column=fmt_col).fill = KEYFILL

def section(ws, r, text):
    ws.cell(row=r, column=1, value=text).font = BOLD
    return r + 1

# ---------------------------------------------------------------- Read me
rm = wb.active; rm.title = 'Read me'
rm.column_dimensions['A'].width = 110
lines = [
    ('Ar0und Pricing Strategy: every price, where it comes from, and how every number is calculated', TITLE),
    ('Companion to the Pricing Strategy page: https://connorshibley.github.io/around-site/research/pricing-strategy/', BLACK),
    ('', BLACK),
    ('How to read this workbook', BOLD),
    ('1. Inputs lists every starting number once: its value, what kind of number it is (below), and exactly where it comes from.', BLACK),
    ('2. Every other sheet calculates from those inputs with live Excel formulas. Click any black number to see its formula; the "How it is calculated" column says the same thing in words.', BLACK),
    ('3. Change a blue input (say, the 4-pack price) and every result downstream updates: margins, contribution, break-even, profit.', BLACK),
    ('4. Checks compares each result with the number shown on the live website. Every row should say TRUE.', BLACK),
    ('', BLACK),
    ('Click any source code (S1, S2 ...) on any sheet to open that source. The full links are on the Sources sheet. Total Wine sometimes blocks automated link checkers, but opens normally in a browser.', BLACK),
    ('', BLACK),
    ('Colour key', BOLD),
    ('Blue text = an input typed in (a source figure or our own decision). Black text = a formula. Green text = a formula that just pulls a value from another sheet. Yellow fill = a headline result.', BLACK),
    ('', BLACK),
    ('Four kinds of number', BOLD),
    ('Sourced: a primary source only: the seller\'s own price page, a government publication, a company\'s SEC filing, or the original research. Blogs, illustrative models and news reports of other people\'s numbers are not used. Every source was reopened and its figure confirmed on December 7, 2026.', BLACK),
    ('Calculated: worked out from the inputs. Nothing calculated is typed in by hand.', BLACK),
    ('Ours (decision): a choice our team made (prices, recipe, 47% bar share, channel split, 76,200-can forecast, launch promotion, photo count, months in storage). No source can prove a decision; the reason is given beside it.', BLACK),
    ('Ours (estimate): the number of free sample cans for the bar trial (one 12-can case per bar a month). The reasoning is given beside it.', BLACK),
    ('', BLACK),
    ('Rounding (so the numbers match the website exactly)', BOLD),
    ('Each unit-cost line is rounded to the cent before adding, giving $1.51. The waterfall rounds each cut to the cent. The average contribution is rounded to $0.97 before break-even, so every formula checks on a calculator. Unrounded versions are shown beside them.', BLACK),
    ('', BLACK),
    ('One item not rechecked on December 7, 2026', BOLD),
    ("Ghia Le Spritz at $16.99 (Target): Target's site would not load the price that day. It was confirmed earlier in the project; open the Target link on the Sources sheet before presenting.", BLACK),
    ('', BLACK),
    ('Textbook: Boone & Kurtz, Contemporary Marketing, 20th ed., Chapters 13 and 14 (Cengage, 2026).', BLACK),
]
for i, (t, f) in enumerate(lines, 1):
    c = rm.cell(row=i, column=1, value=t); c.font = f; c.alignment = WRAP

# ---------------------------------------------------------------- Sources
src = sheet('Sources', 'Sources', 'Every outside source, the figure it backs, and when it was checked.',
            ['ID', 'Source', 'Figure used', 'Date', 'Checked', 'Link'], [7, 44, 46, 16, 26, 60])
SOURCES = [
    ('S2', 'TricorBraun, Ball 8.4 oz slim can', '$2,750 per pallet of 9,962 cans ($0.28 each)', 'product page', CHECKED, URL['tricorbraunCan']),
    ('S3', 'TricorBraun, Ball 200 aluminum can end', '$470 per case of 5,175 ($0.09 each), the 200 lid that fits our can', 'product page', CHECKED, URL['tricorbraunEnd']),
    ('S4', 'WebstaurantStore, PakTech 4-pack can carrier', '$142.49 per case of 750 ($0.19 each)', 'product page', CHECKED, URL['paktech']),
    ('S5', 'Crown, 250 ml standard beverage can', 'Can size 250 ml (Crown labels it 8.3 oz; 250 ml is exactly 8.45 US fl oz)', 'product page', CHECKED, URL['crownCan']),
    ('S7', 'Uline, 12 x 12 x 12 in. box (S-4125)', '$1.16 per box at every quantity tier', 'product page', CHECKED, URL['ulineBox']),
    ('S8', 'Stripe pricing', '2.9% + 30¢ per successful domestic card transaction', 'pricing page', CHECKED, URL['stripe']),
    ('S9', 'Shopify pricing', 'Basic plan $29 a month, billed yearly', 'pricing page', CHECKED, URL['shopify']),
    ('S11', 'Insureon, food business insurance cost', 'Average $563 a year ($47 a month) for general liability', 'cost page', CHECKED, URL['insureon']),
    ('S14', 'Village Super Market, Q1 fiscal 2027 results (SEC Exhibit 99.1)', 'Gross profit 28.21% of sales (vs 28.31%); runs three Gourmet Garage markets in New York City', 'Dec 1, 2026', CHECKED, URL['villageMargin']),
    ('S17', 'Total Wine, Lyre\'s Amalfi Spritz 4-pack, 8.4 oz cans', '$15.99', 'product page', CHECKED, URL['lyres']),
    ('S18', 'Target, Ghia Le Spritz 4-pack, 8.4 fl oz cans', '$16.99', 'product page', 'NOT rechecked Dec 6 (Target blocked the price); confirmed earlier', URL['ghia']),
    ('S19', 'H-E-B, Mingle Cranberry Cosmo 4-pack, 12 oz cans', '$13.99 ($0.29 per oz on H-E-B\'s page)', 'product page', CHECKED, URL['mingle']),
    ('S20', 'NIQ, Non-Alcohol Beer, Wine and Spirits (slide 24)', 'NA spirits RTDs +123.2% in dollars, 64% of NA spirits dollars; stores, 52 weeks to Aug 2, 2025', 'Aug 2025', CHECKED, URL['niqRtd']),
    ('S24', 'Ar0und survey (Marketing Decisions & Measurement page)', '51 responses; target group of 15: 2.47 bartender vs 1.67 shelf; bar visits 20 + 11 + 2 of 51', 'Oct 31-Nov 2, 2026', 'Our own data', 'https://connorshibley.github.io/around-site/research/marketing-decisions-and-measurement/'),
    ('S25', 'Ar0und, Ethics & Social Responsibility (Unit 1)', 'Partners receive a 3% commission on every can sold', 'Unit 1', 'Our own decision', 'https://connorshibley.github.io/around-site/research/ethics-and-social-responsibility/'),
    ('S26', 'Boone & Kurtz, Contemporary Marketing, 20th ed.', 'Chapters 13-14: pricing objectives, strategies, markup, break-even, forecasting methods', '2026', 'Textbook', ''),
    ('S33', 'USPTO fee schedule (last revised November 1, 2026)', 'Base application, per class: $350', 'Nov 1, 2026', CHECKED, URL['uspto']),
    ('S42', 'Micropackers, co-packing pricing', '"$500 setup per SKU and $0.50 per can"; the per-can fee covers labor, water and carbon dioxide; standard-width cans, slim cans "coming online soon"', 'page', CHECKED, URL['micropackers']),
    ('S47', 'Warp, pallet delivery in New York City', 'A single 500 lb pallet from Edison NJ to Manhattan: $161.09, all-inclusive (checked July 23, 2026)', 'Jul 23, 2026', CHECKED, URL['warpDelivery']),
    ('S48', 'Warp, pallet storage rate card', 'Receiving $31.00, storage $23.00 a month, outbound handling $10.50, per pallet; same at every center incl. New Jersey', 'effective Nov 2026', CHECKED, URL['warpStorage']),
    ('S49', 'soona, pricing', '"$39 per photo"; "$149 studio fee (per booking)"', 'page', CHECKED, URL['soona']),
    ('S50', 'Zevia, Q4 and full year 2025 results (SEC Exhibit 99.1)', '"Gross profit margin was 48.0%"; gross profit $77,420K, cost of goods sold $83,839K', 'Feb 25, 2026', CHECKED, URL['zeviaMargin']),
    ('S40', 'USDA ERS, Sugar and Sweeteners Outlook, SSS-M-459 (page 2)', 'Refined beet sugar quotes "between 60 to 63 cents per pound"', 'Nov 17, 2026', CHECKED, URL['usdaSugar']),
    ('S41', "Nature's Flavors, organic orange juice concentrate", '5 gal. $561.97, $0.88 an ounce', 'product page', CHECKED, URL['naturesFlavorsOJ']),
    ('S43', 'USPS Notice 123, Ground Advantage commercial parcels', '14 lb, zone 4: $18.18 (effective Oct 4, 2026; includes a temporary holiday increase to Jan 17, 2027)', 'Oct 4, 2026', CHECKED, URL['usps']),
    ('S44', 'USPS DMM 223.1.4, dimensional weight', 'Over 1 cubic foot: round each side up to the inch, length × width × height ÷ 166, round up to the pound', 'page', CHECKED, URL['uspsDim']),
    ('S45', 'UNFI, Q4 and fiscal 2026 results (SEC Exhibit 99.1)', 'Fiscal 2026 gross profit $4,196M on net sales $31,152M', 'Sep 8, 2026', CHECKED, URL['unfi']),
    ('S46', 'NIQ, 2025 Beverage Alcohol Year in Review', 'Non-alcohol beer, wine and spirits "surpassing $1 Billion in sales"', 'Jan 15, 2026', CHECKED, URL['niqYear']),
    ('S39', '4OVER4, Roll Beverage Labels', '4 x 6 in. White BOPP, 25,000 labels: $4,212.19 after a $250 promotional discount ($4,462.19 without it), about $0.18 each', 'Dec 7, 2026', 'Checked Dec 7, 2026', 'https://www.4over4.com/product/roll-beverage-labels'),
]
for i, s in enumerate(SOURCES, 5):
    put(src, i, s)
    if s[5].startswith('http'):
        src.cell(row=i, column=6).hyperlink = s[5]; src.cell(row=i, column=6).font = Font(name=F, color='0563C1', underline='single')

# ---------------------------------------------------------------- Inputs
inp = sheet('Inputs', 'Inputs: every starting number, once',
            'Blue = typed in. Each has a name (column A) that the formulas on the other sheets use.',
            ['Name used in formulas', 'Input', 'Value', 'Unit', 'Kind', 'Source', 'Where the number comes from'],
            [20, 38, 12, 12, 12, 8, 70])
INPUTS = [
    ('Our prices (decisions)', None),
    ('Price_4pack', '4-pack, online', 15.99, USD, '$ per pack', 'Ours', 'S17', 'Matched to Lyre\'s Amalfi Spritz, $15.99 at Total Wine'),
    ('Price_8pack', '8-pack, online', 30.99, USD, '$ per pack', 'Ours', '', 'Quantity discount: $3.87 a can, about 3% off the 4-pack'),
    ('Price_12pack', '12-pack, online (ships free)', 45.99, USD, '$ per pack', 'Ours', '', 'Quantity discount: $3.83 a can, about 4% off; still meets the 48% target margin'),
    ('Price_Starter', 'World Tour starter pack (6 cans), one per customer, ships free', 21.99, USD, '$ per pack', 'Ours', '', 'Trial offer: two of each drink'),
    ('Price_BarCase', 'Bar case of 12', 36.00, USD, '$ per case', 'Ours', '', 'Wholesale price to bars (For bars page)'),
    ('Price_GrocSingle', 'Grocery single can', 4.99, USD, '$ per can', 'Ours', '', 'Stores set their own shelf prices; ours are suggestions'),
    ('Price_Groc4', 'Grocery 4-pack', 15.99, USD, '$ per pack', 'Ours', '', 'Same as our online 4-pack'),
    ('Pricing rules (decisions)', None),
    ('Zevia_Gross_Profit', 'Zevia full-year 2025 gross profit', 77420, USD0, '$ thousand', 'Sourced', 'S50', 'SEC Exhibit 99.1, Feb 25, 2026'),
    ('Zevia_Net_Sales', 'Zevia full-year 2025 net sales', 161259, USD0, '$ thousand', 'Sourced', 'S50', 'Gross profit $77,420 + cost of goods sold $83,839'),
    ('Target_Margin', 'Target gross margin: Zevia\'s 2025 gross margin', '=ROUND(Zevia_Gross_Profit/Zevia_Net_Sales,2)', PCT0, '%', 'Calculated', 'S50', 'Zevia reports "Gross profit margin was 48.0%"; a public better-for-you soda company, so its real margin is our goal'),
    ('Free_Ship_From', 'Free shipping from', 40, USD0, '$ order', 'Ours', '', 'Promotional pricing'),
    ('Bar_Disc_Pct', 'Bar quantity discount', 0.05, PCT0, '%', 'Ours', '', 'Same for every bar (Robinson-Patman Act)'),
    ('Bar_Disc_Cases', 'Bar discount applies from', 10, NUM, 'cases', 'Ours', '', ''),
    ('Menu_Price', 'Example bar menu price per drink', 12, USD, '$ per drink', 'Ours', '', 'For bars page suggests $10-$14'),
    ('Points_Per_Dollar', 'Reward points per $1 spent', 1, NUM, 'points', 'Ours', '', 'Rewards page'),
    ('Reward_Points', 'Points needed for a reward', 100, NUM, 'points', 'Ours', '', 'Rewards page'),
    ('Reward_Value', 'Reward value', 5, USD, '$ off', 'Ours', '', 'Rewards page'),
    ('Royalty_Pct', 'Bartender commission on every can, every channel', 0.03, PCT0, '%', 'Ours', 'S25', 'Unit 1 Ethics & Social Responsibility'),
    ('Variable cost inputs', None),
    ('Can_Pallet_Price', 'Can body: price per pallet', 2750, USD0, '$', 'Sourced', 'S2', 'TricorBraun, Ball 8.4 oz slim can'),
    ('Cans_Per_Pallet', 'Can body: cans per pallet', 9962, NUM, 'cans', 'Sourced', 'S2', 'TricorBraun'),
    ('Lid_Case_Price', 'Lid: price per case', 470, USD0, '$', 'Sourced', 'S3', 'TricorBraun, Ball 200 can end'),
    ('Lids_Per_Case', 'Lid: lids per case', 5175, NUM, 'lids', 'Sourced', 'S3', 'TricorBraun'),
    ('Carrier_Case_Price', '4-pack carrier: price per case', 142.49, USD, '$', 'Sourced', 'S4', 'WebstaurantStore, PakTech'),
    ('Carriers_Per_Case', '4-pack carrier: carriers per case', 750, NUM, 'carriers', 'Sourced', 'S4', 'WebstaurantStore'),
    ('Cans_Per_Carrier', 'Cans per carrier', 4, NUM, 'cans', 'Ours', '', 'A 4-pack'),
    ('Sugar_g', 'Recipe: sugar per can', 20, NUM, 'grams', 'Ours (decision)', '', 'Our recipe'),
    ('Sugar_Price_Lb', 'Refined sugar, per pound', 0.615, '$0.000', '$ per lb', 'Sourced', 'S40', 'Middle of USDA\'s 60 to 63 cents a pound'),
    ('Grams_Per_Lb', 'Grams per pound', 453.592, '0.000', 'g', 'Fact', '', 'Standard conversion'),
    ('OJ_Oz', 'Recipe: orange concentrate per can', 0.15, NUM2, 'fl oz', 'Ours (decision)', '', 'Our recipe'),
    ('OJ_Pail_Price', 'Orange concentrate, 5 gal', 561.97, USD, '$', 'Sourced', 'S41', "Nature's Flavors, organic, 65 Brix"),
    ('OJ_Pail_Oz', 'Fluid ounces in 5 gallons', 640, NUM, 'fl oz', 'Fact', '', '5 × 128'),
    ('Label_Roll_Price', 'Label roll: 25,000 labels, 4 x 6 in. waterproof White BOPP', 4462.19, USD, '$ per roll', 'Sourced', 'S39', '4OVER4 shows $4,212.19 after a $250 promotional discount; we use the price without it. Size is our choice: covers ~4 in. of the 5.17 in. can'),
    ('Labels_Per_Roll', 'Labels in that order', 25000, NUM, 'labels', 'Sourced', 'S39', 'About one flavor\'s Year 1 labels (76,200 / 3 = 25,400)'),
    ('CoPack_Cost', 'Co-packing per can, with water and CO2', 0.50, USD, '$ per can', 'Sourced', 'S42', 'Micropackers. Fills standard-width cans; slim cans coming soon, so a stand-in for a slim-can price'),
    ('Pallet_Lb', 'Pallet weight in Warp\'s published price', 500, NUM, 'lb', 'Sourced', 'S47', 'Warp prices a single 500 lb pallet'),
    ('Grams_Per_ML', 'Weight of 1 ml of a water-based drink', 1, NUM, 'g', 'Fact', '', 'Water weighs 1 g a ml'),
    ('Cans_Per_Freight_Pallet', 'Full cans in a 500 lb pallet', '=ROUNDDOWN(Pallet_Lb/(Can_ML*Grams_Per_ML/Grams_Per_Lb),0)', NUM, 'cans', 'Calculated', 'S47', '250 ml ≈ 250 g = 0.551 lb a can; 500 ÷ 0.551 = 907. The empty can is left out, which slightly understates freight and storage per can'),
    ('Pallet_Freight', 'Pallet delivery, Edison NJ to Manhattan', 161.09, USD, '$ per pallet', 'Sourced', 'S47', 'Warp, checked July 23, 2026'),
    ('Wh_Receive', 'Warehouse: receiving', 31, USD, '$ per pallet', 'Sourced', 'S48', 'Warp rate card, effective Nov 2026'),
    ('Wh_Store', 'Warehouse: storage', 23, USD, '$ per pallet a month', 'Sourced', 'S48', 'Warp rate card, effective Nov 2026'),
    ('Wh_Out', 'Warehouse: outbound handling', 10.50, USD, '$ per pallet', 'Sourced', 'S48', 'Warp rate card, effective Nov 2026'),
    ('Wh_Months', 'Months each pallet stays in storage', 1, NUM, 'months', 'Ours (decision)', '', 'We hold about a month of stock'),
    ('Fixed cost inputs (Year 1)', None),
    ('Launch_Promo', 'Launch promotion', 50000, USD0, '$', 'Ours (decision)', '', 'About 21% of Year 1 revenue (76,200 cans × $3.08 ≈ $235,000); also covers store promotions (trade spend)'),
    ('Shopify_Monthly', 'Shopify Basic, per month billed yearly', 29, USD0, '$ a month', 'Sourced', 'S9', 'Shopify pricing'),
    ('Insurance', 'General liability insurance, per year', 563, USD0, '$', 'Sourced', 'S11', 'Insureon average for food and beverage businesses'),
    ('Drinks', 'Number of drinks', 3, NUM, 'drinks', 'Ours', '', 'Paloma, Summer Spritz, Yuzu Gin Fizz'),
    ('Setup_Fee', 'Co-packer setup fee per drink', 500, USD0, '$', 'Sourced', 'S42', 'Micropackers: $500 setup per SKU'),
    ('Trademark', 'Trademark application', 350, USD0, '$', 'Sourced', 'S33', 'USPTO base application fee, $350 per class; one class (32, non-alcoholic beverages); no lawyer'),
    ('Trial_Bars', 'Bars in the 90-day trial', 25, NUM, 'bars', 'Ours (decision)', '', 'Same 25 bars as the forecast check'),
    ('Trial_Months', 'Length of the bar trial', 3, NUM, 'months', 'Ours (decision)', '', '90 days'),
    ('Sample_Cans', 'Free sample cans per bar each month', 12, NUM, 'cans', 'Ours (estimate)', '', 'One 12-can case per bar a month'),
    ('Photos', 'Product photos', 30, NUM, 'photos', 'Ours (decision)', '', '10 for each of our 3 drinks'),
    ('Photo_Price', 'Price per photo', 39, USD0, '$', 'Sourced', 'S49', 'soona'),
    ('Studio_Fee', 'Studio fee per booking', 149, USD0, '$', 'Sourced', 'S49', 'soona; one booking'),
    ('Channel inputs', None),
    ('Share_Bars', 'Bars: share of Year 1 cans', 0.47, PCT, '%', 'Ours (decision)', '', 'Leading with bars from our Unit 3 target market decision. Not the SpotOn 47% (a different statistic)'),
    ('Retailer_Margin', 'Store keeps (grocery)', 0.2821, '0.00%', '% of shelf price', 'Sourced', 'S14', 'Village Super Market gross margin; we launch in New York'),
    ('UNFI_Gross_Profit', 'UNFI fiscal 2026 gross profit', 4196, USD0, '$ million', 'Sourced', 'S45', 'SEC Exhibit 99.1'),
    ('UNFI_Net_Sales', 'UNFI fiscal 2026 net sales', 31152, USD0, '$ million', 'Sourced', 'S45', 'SEC Exhibit 99.1'),
    ('Distributor_Margin', 'Distributor keeps (grocery)', '=ROUND(UNFI_Gross_Profit/UNFI_Net_Sales,3)', PCT, '% of what store pays', 'Calculated', 'S45', 'UNFI gross profit ÷ net sales = 13.47%, rounded to 13.5%'),
    ('Box_L', 'Box outside length', 12.375, '0.000', 'in', 'Sourced', 'S7', 'Uline S-4125 outside: 12 3/8 x 12 3/8 x 12 5/8 in.'),
    ('Box_W', 'Box outside width', 12.375, '0.000', 'in', 'Sourced', 'S7', ''),
    ('Box_H', 'Box outside height', 12.625, '0.000', 'in', 'Sourced', 'S7', ''),
    ('DIM_Divisor', 'USPS dimensional-weight divisor', 166, NUM, 'cu in per lb', 'Sourced', 'S44', 'DMM 223.1.4'),
    ('Ship_Per_Order', 'Online shipping per 12-pack order (14 lb, zone 4)', 18.18, USD, '$ per order', 'Sourced', 'S43', 'USPS Ground Advantage commercial. 14 lb is the dimensional weight (Contribution sheet); zone 4 is our choice of a middle distance'),
    ('Box_Per_Order', 'Shipping box per order', 1.16, USD, '$ per order', 'Sourced', 'S7', 'Uline S-4125'),
    ('Card_Pct', 'Card fee, percent', 0.029, PCT, '%', 'Sourced', 'S8', 'Stripe'),
    ('Card_Fixed', 'Card fee, fixed', 0.30, USD, '$ per order', 'Sourced', 'S8', 'Stripe'),
    ('Projection inputs', None),
    ('Year1_Cans', 'Year 1 sales forecast', 76200, NUM, 'cans', 'Ours (decision)', 'S26', 'Jury of executive opinion (Ch. 14): our team\'s combined estimate, since we have no sales history'),
    ('Example_Bars', 'Bars in the reality check', 25, NUM, 'bars', 'Ours (illustrative)', '', ''),
    ('Example_Stores', 'Stores in the reality check', 15, NUM, 'stores', 'Ours (illustrative)', '', ''),
    ('Weeks', 'Weeks in a year', 52, NUM, 'weeks', 'Fact', '', ''),
    ('Cans_Per_Case', 'Cans per case', 12, NUM, 'cans', 'Ours', '', ''),
    ('Competitor and can-size inputs', None),
    ('Lyres_4pack', 'Lyre\'s Amalfi Spritz 4-pack (Total Wine)', 15.99, USD, '$', 'Sourced', 'S17', ''),
    ('Lyres_Oz', 'Lyre\'s can size', 8.4, NUM1, 'fl oz', 'Sourced', 'S17', ''),
    ('Ghia_4pack', 'Ghia Le Spritz 4-pack (Target)', 16.99, USD, '$', 'Sourced', 'S18', 'Not rechecked Dec 6, 2026: Target blocked the price'),
    ('Ghia_Oz', 'Ghia can size', 8.4, NUM1, 'fl oz', 'Sourced', 'S18', ''),
    ('Mingle_4pack', 'Mingle Cranberry Cosmo 4-pack (H-E-B)', 13.99, USD, '$', 'Sourced', 'S19', ''),
    ('Mingle_Oz', 'Mingle can size', 12, NUM1, 'fl oz', 'Sourced', 'S19', ''),
    ('Can_ML', 'Our can size', 250, NUM, 'ml', 'Sourced', 'S5', 'Standard 250 ml can'),
    ('ML_Per_Oz', 'Millilitres per US fluid ounce', 29.5735, '0.0000', 'ml', 'Fact', '', 'Standard conversion'),
]
NAMES = {}
r = 5
for row in INPUTS:
    if row[1] is None:
        r = section(inp, r + (1 if r > 5 else 0), row[0]); continue
    name, label, val, fmt, unit, kind, sid, note = row
    put(inp, r, [name, label, val, unit, kind, sid, note], fonts={3: BLACK if str(val).startswith('=') else BLUE})
    inp.cell(row=r, column=3).number_format = fmt
    wb.defined_names[name] = DefinedName(name, attr_text=f"Inputs!$C${r}")
    NAMES[name] = r
    r += 1

# ---------------------------------------------------------------- Calculation sheets
CALC_COLS = ['Item', 'Value', 'How it is calculated', 'Kind', 'Notes']
CALC_W = [40, 14, 58, 14, 52]

def calc(ws, r, label, formula, fmt, words, kind='Calculated', note='', name=None, key=False, link=False):
    put(ws, r, [label, formula, words, kind, note], fonts={2: GREEN if link else BLACK}, fmt=fmt, key=key)
    if name:
        wb.defined_names[name] = DefinedName(name, attr_text=f"'{ws.title}'!$B${r}")
    return r + 1

# Unit cost
uc = sheet('Unit cost', 'Variable cost per can: $1.51', 'Each line is rounded to the cent (as on the website), then added.',
           ['Item', 'Exact', 'Per can (rounded)', 'How it is calculated', 'Kind', 'Source'], [30, 12, 16, 50, 20, 8])
LINES = [
    ('Ingredients', '=Sugar_g/Grams_Per_Lb*Sugar_Price_Lb+OJ_Oz*OJ_Pail_Price/OJ_Pail_Oz', '20 g sugar at USDA price + 0.15 fl oz concentrate at Nature\'s Flavors price', 'Calculated (our recipe)', 'S40', 'UC_Ingredients'),
    ('Can body (250 ml slim can)', '=Can_Pallet_Price/Cans_Per_Pallet', 'Pallet price ÷ cans per pallet', 'Sourced', 'S2', 'UC_Can'),
    ('Can end (lid)', '=Lid_Case_Price/Lids_Per_Case', 'Case price ÷ lids per case', 'Sourced', 'S3', 'UC_Lid'),
    ('Label', '=Label_Roll_Price/Labels_Per_Roll', 'Roll price ÷ labels in the order', 'Sourced (list price)', 'S39', 'UC_Label'),
    ('Co-packing, with water and CO2', '=CoPack_Cost', 'Micropackers\' published per-can fee', 'Sourced (stand-in)', 'S42', 'UC_CoPack'),
    ('4-pack carrier', '=Carrier_Case_Price/Carriers_Per_Case/Cans_Per_Carrier', 'Case price ÷ carriers per case ÷ 4 cans', 'Sourced', 'S4', 'UC_Carrier'),
    ('Pallet freight to New York City', '=Pallet_Freight/Cans_Per_Freight_Pallet', '$161.09 a pallet ÷ 907 cans', 'Calculated', 'S47', 'UC_Freight'),
    ('Warehouse (receive, one month, ship out)', '=(Wh_Receive+Wh_Store*Wh_Months+Wh_Out)/Cans_Per_Freight_Pallet', '($31.00 + $23.00 + $10.50) ÷ 907 cans', 'Calculated', 'S48', 'UC_Warehouse'),
]
r = 5
for label, f, words, kind, sid, nm in LINES:
    put(uc, r, [label, f, f'=ROUND(B{r},2)', words, kind, sid], fonts={2: BLACK, 3: BLACK})
    uc.cell(row=r, column=2).number_format = '$0.0000'; uc.cell(row=r, column=3).number_format = USD
    r += 1
put(uc, r, ['Unit cost per can', f'=SUM(B5:B{r-1})', f'=SUM(C5:C{r-1})', 'Sum of the rounded lines', 'Calculated', ''], fonts={1: BOLD, 3: BOLD})
uc.cell(row=r, column=2).number_format = '$0.0000'; uc.cell(row=r, column=3).number_format = USD; uc.cell(row=r, column=3).fill = KEYFILL
wb.defined_names['Unit_Cost'] = DefinedName('Unit_Cost', attr_text=f"'Unit cost'!$C${r}")
r += 2
r = section(uc, r, 'How solid is the $1.51?')
put(uc, r, ['Published supplier prices (can, lid, label, co-packing, carrier)', None, '=C6+C7+C8+C9+C10', '', '', '']); uc.cell(row=r, column=3).number_format = USD; r += 1
put(uc, r, ['Calculated from published prices (ingredients, freight, warehouse)', None, '=C5+C11+C12', '', '', '']); uc.cell(row=r, column=3).number_format = USD; r += 1

# Fixed costs
fx = sheet('Fixed costs', 'Fixed costs, Year 1: $55,439', 'Every line uses a published price except the launch promotion, our decision.', CALC_COLS, CALC_W)
r = 5
r = calc(fx, r, 'Launch promotion', '=Launch_Promo', USD0, 'From Inputs', 'Ours (decision)', 'Also covers store promotions (trade spend)', link=True)
r = calc(fx, r, 'Online store (Shopify Basic)', '=Shopify_Monthly*12', USD0, '$29 a month × 12', 'Sourced', 'S9')
r = calc(fx, r, 'Liability insurance', '=Insurance', USD0, 'From Inputs', 'Sourced', 'S11', link=True)
r = calc(fx, r, 'Trademark application', '=Trademark', USD0, 'From Inputs', 'Sourced', 'S33', link=True)
r = calc(fx, r, 'Co-packer setup', '=Drinks*Setup_Fee', USD0, '3 drinks × $500', 'Sourced', 'S42')
r = calc(fx, r, '90-day bar trial samples', '=Trial_Bars*Trial_Months*Sample_Cans*Unit_Cost', USD0, '25 bars × 3 months × 12 cans = 900 cans × unit cost', 'Calculated')
r = calc(fx, r, 'Product photos', '=Photos*Photo_Price+Studio_Fee', USD0, '30 photos × $39 + $149 studio fee', 'Sourced', 'S49')
r = calc(fx, r, 'Total fixed costs', f'=SUM(B5:B{r-1})', USD0, 'Sum of all lines', name='Fixed_Total', key=True)

# Prices & margins
pm = sheet('Prices & margins', 'Prices, markup and gross margin',
           'Markup = (price − cost) ÷ cost. Gross margin = (price − cost) ÷ price. Grocery uses what Ar0und is paid after the store and distributor.',
           ['Product', 'Price', 'Cans', 'Price per can', 'Ar0und is paid per can', 'Unit cost', 'Markup', 'Gross margin', 'How "paid per can" is calculated'],
           [34, 11, 7, 13, 16, 11, 10, 12, 52])
r = 5
r = section(pm, r, 'What we keep from a grocery sale')
put(pm, r, ['Share of shelf price Ar0und keeps (grocery)', '=(1-Retailer_Margin)*(1-Distributor_Margin)', None, None, None, None, None, None, '(1 − 28.21%) × (1 − 13.5%): the store takes its cut, then the distributor takes 13.5% of what the store pays'])
pm.cell(row=r, column=2).number_format = '0.00%'
wb.defined_names['Groc_Keep'] = DefinedName('Groc_Keep', attr_text=f"'Prices & margins'!$B${r}")
r += 2
r = section(pm, r, 'Every product')
PRODUCTS = [
    ('4-pack, online', 'Price_4pack', 4, False), ('World Tour starter pack, online', 'Price_Starter', 6, False),
    ('8-pack, online', 'Price_8pack', 8, False), ('12-pack, online', 'Price_12pack', 12, False),
    ('Bar case of 12, bars', 'Price_BarCase', 12, False), ('Single can, grocery', 'Price_GrocSingle', 1, True),
    ('4-pack, grocery', 'Price_Groc4', 4, True),
]
for label, nm, cans, groc in PRODUCTS:
    paid = f'=D{r}*Groc_Keep' if groc else f'=D{r}'
    put(pm, r, [label, f'={nm}', cans, f'=B{r}/C{r}', paid, '=Unit_Cost', f'=(E{r}-F{r})/F{r}', f'=(E{r}-F{r})/E{r}',
                'Price per can × share Ar0und keeps' if groc else 'The full price (we sell direct)'], fonts={2: GREEN, 3: BLUE, 6: GREEN})
    for col, fm in zip('BDEF', [USD, USD, USD, USD]): pm[f'{col}{r}'].number_format = fm
    pm[f'G{r}'].number_format = PCT0; pm[f'H{r}'].number_format = PCT
    if label == '4-pack, online':
        wb.defined_names['Online_Margin'] = DefinedName('Online_Margin', attr_text=f"'Prices & margins'!$H${r}")
        wb.defined_names['Online_Markup'] = DefinedName('Online_Markup', attr_text=f"'Prices & margins'!$G${r}")
    r += 1
r += 1
r = section(pm, r, 'Margin method: is $15.99 high enough?')
pm.column_dimensions['B'].width = 11
for label, f, fmt, words in [
    ('Price floor per can at our 48% target margin', '=ROUND(Unit_Cost/(1-Target_Margin),2)', USD, 'Unit cost ÷ (1 − target margin) = $1.51 ÷ 0.52'),
    ('Price floor for a 4-pack', f'=B{r}*4', USD, 'Floor per can × 4'),
    ('Our 4-pack clears the floor?', f'=Price_4pack>=B{r+1}', None, 'TRUE if $15.99 ≥ the floor'),
]:
    put(pm, r, [label, f, None, None, None, None, None, None, words]); pm.cell(row=r, column=2).number_format = fmt or 'General'
    if r == pm.max_row and 'floor per can' in label: pass
    r += 1
wb.defined_names['Floor_Per_Can'] = DefinedName('Floor_Per_Can', attr_text=f"'Prices & margins'!$B${r-3}")
wb.defined_names['Floor_4pack'] = DefinedName('Floor_4pack', attr_text=f"'Prices & margins'!$B${r-2}")
r += 1
r = section(pm, r, 'Other price facts')
for label, f, fmt, words in [
    ('Bar pour cost at a $12 menu price', '=(Price_BarCase/Cans_Per_Case)/Menu_Price', PCT0, '$3.00 can ÷ $12 drink'),
    ('Bar case after the 5% discount (10+ cases)', '=Price_BarCase*(1-Bar_Disc_Pct)', USD, '$36.00 × 0.95'),
    ('Discounted price per can', f'=B{r+1}/Cans_Per_Case', USD, '$34.20 ÷ 12'),
    ('Rewards: share of spending given back', '=Reward_Value/(Reward_Points/Points_Per_Dollar)', PCT0, '$5 off for every 100 points = every $100 spent'),
]:
    put(pm, r, [label, f, None, None, None, None, None, None, words]); pm.cell(row=r, column=2).number_format = fmt
    r += 1
wb.defined_names['Rewards_Back'] = DefinedName('Rewards_Back', attr_text=f"'Prices & margins'!$B${r-1}")
wb.defined_names['Bar_Disc_Per_Can'] = DefinedName('Bar_Disc_Per_Can', attr_text=f"'Prices & margins'!$B${r-2}")

# Grocery waterfall
gw = sheet('Grocery waterfall', 'Grocery price waterfall, one 4-pack', 'Each cut is rounded to the cent, as on the website.', CALC_COLS, CALC_W)
r = 5
r = calc(gw, r, 'Shelf price', '=Price_Groc4', USD, 'Our shelf price', 'Ours', '', link=True)
r = calc(gw, r, 'Store keeps 28.21%', f'=ROUND(B{r-1}*Retailer_Margin,2)', USD, '$15.99 × 28.21%', 'Calculated', 'S14')
r = calc(gw, r, 'Store pays the distributor', f'=B{r-2}-B{r-1}', USD, '$15.99 − $4.51')
r = calc(gw, r, 'Distributor keeps 13.5%', f'=ROUND(B{r-1}*Distributor_Margin,2)', USD, '$11.48 × 13.5%', 'Calculated', 'S45')
r = calc(gw, r, 'Ar0und is paid', f'=B{r-2}-B{r-1}', USD, '$11.48 − $1.55', name='Groc_Paid_4pack', key=True)
r = calc(gw, r, 'Ar0und is paid per can', f'=B{r-1}/4', USD, '$9.93 ÷ 4 = $2.4825, shown as $2.48', name='Groc_Paid_Can')

# Contribution
ct = sheet('Contribution', 'Contribution by channel', 'Contribution = paid per can − unit cost − channel costs − 3% bartender commission.',
           ['Item', 'Bars', 'Online', 'Grocery', 'How it is calculated'], [40, 13, 13, 13, 66])
r = 5
r = section(ct, r, 'Online order costs (one free-shipping 12-pack)')
put(ct, r, ['USPS billed weight (dimensional)', None, '=ROUNDUP(ROUNDUP(Box_L,0)*ROUNDUP(Box_W,0)*ROUNDUP(Box_H,0)/DIM_Divisor,0)', None, '13 × 13 × 13 = 2,197 cu in ÷ 166 = 13.2, rounded up to 14 lb; more than the 12 cans weigh (S44)']); ct.cell(row=r, column=3).number_format = '0 "lb"'; r += 1
ONLINE = [
    ('Shipping', '=Ship_Per_Order', 'USPS Ground Advantage commercial, 14 lb, zone 4 (S43)'),
    ('Box', '=Box_Per_Order', 'Uline S-4125 (S7)'),
    ('Card fee', '=Price_12pack*Card_Pct+Card_Fixed', '2.9% × $45.99 + $0.30 (S8)'),
]
o0 = r
for label, f, words in ONLINE:
    put(ct, r, [label, None, f, None, words]); ct.cell(row=r, column=3).number_format = USD; r += 1
put(ct, r, ['Per order, before rewards', None, f'=SUM(C{o0}:C{r-1})', None, 'Shipping + box + card fee']); ct.cell(row=r, column=3).number_format = USD; r += 2
order_row = r - 2
r = section(ct, r, 'Per can')
rows = {}
def crow(label, b, o, g, words, fmt=USD, key=False, bold=False):
    global r
    put(ct, r, [label, b, o, g, words], fonts={1: BOLD} if bold else None)
    for col in 'BCD':
        ct[f'{col}{r}'].number_format = fmt
        if key: ct[f'{col}{r}'].fill = KEYFILL
    rows[label] = r; r += 1
crow('Share of Year 1 cans', '=Share_Bars', '=(1-Share_Bars)/2', '=(1-Share_Bars)/2', 'Bars 47% is our decision; the rest is split evenly (our decision, with no sales history to split it otherwise). Online is modelled as the discounted $45.99 12-pack', PCT)
crow('Product modelled', 'Bar case of 12', '12-pack', '4-pack', '', 'General')
crow('Ar0und is paid per can', '=Price_BarCase/Cans_Per_Case', '=Price_12pack/12', '=Price_Groc4*Groc_Keep/4', 'Bars and online: full price. Grocery: shelf price × share kept (unrounded $2.4824)')
crow('Unit cost', '=Unit_Cost', '=Unit_Cost', '=Unit_Cost', "From the Unit cost sheet")
P_ = rows['Ar0und is paid per can']
crow('Shipping, box and card fee', 0, f'=C{order_row}/12', 0, 'Online only: per-order costs ÷ 12 cans')
crow('Rewards', 0, f'=C{P_}*Rewards_Back', 0, 'Online only: 5% back, as if every customer redeems')
crow('Channel costs', f'=B{r-2}+B{r-1}', f'=C{r-2}+C{r-1}', f'=D{r-2}+D{r-1}', 'Online total about $1.94 a can')
crow('Bartender commission', f'=B{P_}*Royalty_Pct', f'=C{P_}*Royalty_Pct', f'=D{P_}*Royalty_Pct', '3% of what Ar0und is paid')
C_ = r
crow('Contribution per can', f'=B{P_}-B{P_+1}-B{C_-2}-B{C_-1}', f'=C{P_}-C{P_+1}-C{C_-2}-C{C_-1}', f'=D{P_}-D{P_+1}-D{C_-2}-D{C_-1}', 'Paid − unit cost − channel costs − commission', key=True, bold=True)
S_ = rows['Share of Year 1 cans']
for col, nm in zip('BCD', ['Bars', 'Online', 'Grocery']):
    wb.defined_names[f'Contrib_{nm}'] = DefinedName(f'Contrib_{nm}', attr_text=f"Contribution!${col}${C_}")
    wb.defined_names[f'Share_{nm}_Calc'] = DefinedName(f'Share_{nm}_Calc', attr_text=f"Contribution!${col}${S_}")
wb.defined_names['Online_Costs_Can'] = DefinedName('Online_Costs_Can', attr_text=f"Contribution!$C${C_-2}")
r += 1
crow('Bar contribution after the 5% discount', '=Bar_Disc_Per_Can-Unit_Cost-Bar_Disc_Per_Can*Royalty_Pct', None, None, '$2.85 − $1.51 − 3% commission: what a can earns on big bar orders')
put(ct, r, ['Every channel positive?', f'=AND(B{C_}>0,C{C_}>0,D{C_}>0)', None, None, 'TRUE if all three contributions are above zero'])

# Break-even
be = sheet('Break-even', 'Break-even, profit and margin of safety', 'The average is rounded to $0.97 before dividing, as on the website. Unrounded results are shown below.', CALC_COLS, CALC_W)
r = 5
r = calc(be, r, 'Average contribution per can (exact)', '=SUMPRODUCT(Contribution!B{0}:D{0},Contribution!B{1}:D{1})'.format(S_, C_), '$0.0000', '47% × bars + 26.5% × online + 26.5% × grocery', name='Avg_Exact')
r = calc(be, r, 'Average contribution per can (rounded)', '=ROUND(Avg_Exact,2)', USD, 'Rounded to the cent', name='Avg_Contrib', key=True)
r = calc(be, r, 'Fixed costs', '=Fixed_Total', USD0, 'From the Fixed costs sheet', link=True)
r = calc(be, r, 'Break-even point (cans)', '=ROUNDUP(Fixed_Total/Avg_Contrib,0)', NUM, '$55,439 ÷ $0.97 = 57,153.6, rounded up', name='BE_Cans', key=True)
r = calc(be, r, 'Break-even point (cases of 12)', '=ROUNDUP(BE_Cans/Cans_Per_Case,0)', NUM, '57,154 ÷ 12, rounded up', name='BE_Cases')
r = calc(be, r, 'Year 1 forecast (cans)', '=Year1_Cans', NUM, 'Jury of executive opinion', 'Ours (decision)', '', link=True)
r = calc(be, r, 'Year 1 profit', '=Year1_Cans*Avg_Contrib-Fixed_Total', USD0, '76,200 × $0.97 − $55,439', name='Profit', key=True)
r = calc(be, r, 'Margin of safety', '=(Year1_Cans-BE_Cans)/Year1_Cans', PCT, '(76,200 − 57,154) ÷ 76,200', name='Safety', key=True)
r = calc(be, r, 'Each can past break-even adds', '=Avg_Contrib', USD, 'Cost–volume–profit')
r += 1
r = section(be, r, 'Unrounded, for comparison')
r = calc(be, r, 'Break-even with the exact average', '=ROUNDUP(Fixed_Total/Avg_Exact,0)', NUM, '$55,439 ÷ exact average')
r = calc(be, r, 'Margin of safety with the exact average', f'=(Year1_Cans-B{r-1})/Year1_Cans', PCT, 'Sales can fall this far before a loss')
r += 1
r = section(be, r, 'Reality check: the forecast per week')
r = calc(be, r, 'Bars: cans a year', '=Year1_Cans*Share_Bars_Calc', NUM, '76,200 × 47%')
r = calc(be, r, 'Cans per bar per week', f'=ROUND(B{r-1}/Weeks/Example_Bars,0)', NUM, '÷ 52 weeks ÷ 25 bars', name='Wk_Bar')
r = calc(be, r, 'Online: cans a year', '=Year1_Cans*Share_Online_Calc', NUM, '76,200 × 26.5%')
r = calc(be, r, 'Online 12-pack orders per week', f'=ROUND(B{r-1}/Weeks/12,0)', NUM, '÷ 52 weeks ÷ 12 cans an order', name='Wk_Orders')
r = calc(be, r, 'Grocery: cans a year', '=Year1_Cans*Share_Grocery_Calc', NUM, '76,200 × 26.5%')
r = calc(be, r, 'Cans per store per week', f'=ROUND(B{r-1}/Weeks/Example_Stores,0)', NUM, '÷ 52 weeks ÷ 15 stores', name='Wk_Store')

# Competitors
cp = sheet('Competitors', 'Competitive pricing: per can and per ounce', 'Can sizes differ, so compare per ounce too. Per can = 4-pack ÷ 4. Per ounce = 4-pack ÷ (4 × can size).',
           ['Brand', 'Where', '4-pack', 'Can size (fl oz)', 'Per can', 'Per fl oz', 'Source'], [30, 14, 11, 15, 11, 11, 10])
r = 5
for brand, where, p, oz, sid in [('Ghia Le Spritz', 'Target', 'Ghia_4pack', 'Ghia_Oz', 'S18'), ("Lyre's Amalfi Spritz", 'Total Wine', 'Lyres_4pack', 'Lyres_Oz', 'S17'),
                                 ('Mingle (Cranberry Cosmo)', 'H-E-B', 'Mingle_4pack', 'Mingle_Oz', 'S19'), ('Ar0und', 'our Shop page', 'Price_4pack', 'Can_ML/ML_Per_Oz', 'S5')]:
    put(cp, r, [brand, where, f'={p}', f'={oz}', f'=C{r}/4', f'=C{r}/(4*D{r})', sid], fonts={3: GREEN})
    cp[f'C{r}'].number_format = USD; cp[f'D{r}'].number_format = NUM2; cp[f'E{r}'].number_format = USD; cp[f'F{r}'].number_format = USD
    wb.defined_names[f'Comp_{["Ghia","Lyres","Mingle","Ours"][r-5]}_Can'] = DefinedName(f'Comp_{["Ghia","Lyres","Mingle","Ours"][r-5]}_Can', attr_text=f"Competitors!$E${r}")
    wb.defined_names[f'Comp_{["Ghia","Lyres","Mingle","Ours"][r-5]}_Oz'] = DefinedName(f'Comp_{["Ghia","Lyres","Mingle","Ours"][r-5]}_Oz', attr_text=f"Competitors!$F${r}")
    r += 1
r += 1
put(cp, r, ['Competitor range per can', None, None, None, '=MIN(E5:E7)', None, 'Low end'], fonts={}); cp[f'E{r}'].number_format = USD; r += 1
put(cp, r, ['', None, None, None, '=MAX(E5:E7)', None, 'High end']); cp[f'E{r}'].number_format = USD; r += 1
put(cp, r, ['Our $4.00 sits inside the range?', None, None, None, f'=AND(E8>=E{r-2},E8<=E{r-1})', None, 'Perceived value: we don\'t look cheap']); r += 1

# Demand evidence
de = sheet('Demand evidence', 'Consumer demand: the evidence behind the price', 'No calculations depend on these; they support pricing at the market.',
           ['Finding', 'Value', 'How it is calculated', 'Kind', 'Source'], [60, 12, 40, 14, 10])
r = 5
for label, v, fmt, words, kind, sid in [
    ('Non-alcohol beer, wine and spirits sales, 2025 (passed)', 1000000000, USD0, '', 'Sourced', 'S46'),
    ('Growth of ready-to-drink NA cocktails (NA spirits RTDs), dollars', 1.232, PCT, '', 'Sourced', 'S20'),
    ('RTDs share of NA spirits dollars', 0.64, PCT0, '', 'Sourced', 'S20'),
    ('Our target: likelihood to order when a bartender recommends it (1-5)', 2.47, NUM2, '', 'Ours (survey)', 'S24'),
    ('Our target: likelihood to order from a store shelf (1-5)', 1.67, NUM2, '', 'Ours (survey)', 'S24'),
]:
    put(de, r, [label, v, words, kind, sid], fonts={2: BLUE}); de[f'B{r}'].number_format = fmt; r += 1
put(de, r, ['Bartender Lift', f'=B{r-2}-B{r-1}', '2.47 − 1.67', 'Calculated', 'S24']); de[f'B{r}'].number_format = '+0.00'; r += 1
for label, v in [('Survey: go to a bar 1 to 3 times a month', 20), ('Survey: about once a week', 11), ('Survey: more than once a week', 2), ('Survey: total respondents', 51)]:
    put(de, r, [label, v, '', 'Ours (survey)', 'S24'], fonts={2: BLUE}); de[f'B{r}'].number_format = NUM; r += 1
put(de, r, ['Go to a bar at least 1 to 3 times a month', f'=(B{r-4}+B{r-3}+B{r-2})/B{r-1}', '(20 + 11 + 2) ÷ 51 = 64.7%, shown as 65%', 'Calculated', 'S24']); de[f'B{r}'].number_format = PCT

# ---------------------------------------------------------------- Checks
ck = sheet('Checks', 'Checks: every result against the live website', 'On the website = the figure printed on the Pricing Strategy page. Match is TRUE when this workbook gives the same number.',
           ['Figure', 'This workbook', 'On the website', 'Match'], [44, 16, 16, 10])
CHECKS = [
    ('Unit cost per can', '=Unit_Cost', 1.51, USD, 2), ('Price floor per can', '=Floor_Per_Can', 2.90, USD, 2), ('Price floor per 4-pack', '=Floor_4pack', 11.60, USD, 2),
    ('Online markup (4-pack)', '=Online_Markup', 1.65, PCT0, 2), ('Online gross margin (4-pack)', '=Online_Margin', 0.622, PCT, 3),
    ('Grocery: Ar0und paid per 4-pack', '=Groc_Paid_4pack', 9.93, USD, 2), ('Grocery: paid per can', '=Groc_Paid_Can', 2.48, USD, 2),
    ('Online channel costs per can', '=Online_Costs_Can', 1.94, USD, 2),
    ('Contribution, bars', '=Contrib_Bars', 1.40, USD, 2), ('Contribution, online', '=Contrib_Online', 0.27, USD, 2), ('Contribution, grocery', '=Contrib_Grocery', 0.90, USD, 2),
    ('Average contribution', '=Avg_Contrib', 0.97, USD, 2), ('Fixed costs', '=Fixed_Total', 55439, USD0, 0),
    ('Break-even (cans)', '=BE_Cans', 57154, NUM, 0), ('Break-even (cases)', '=BE_Cases', 4763, NUM, 0),
    ('Year 1 profit', '=Profit', 18475, USD0, 0), ('Margin of safety', '=Safety', 0.25, PCT0, 2),
    ('Cans per bar per week', '=Wk_Bar', 28, NUM, 0), ('Online orders per week', '=Wk_Orders', 32, NUM, 0), ('Cans per store per week', '=Wk_Store', 26, NUM, 0),
    ('Ghia per can', '=Comp_Ghia_Can', 4.25, USD, 2), ('Mingle per can', '=Comp_Mingle_Can', 3.50, USD, 2),
    ('Ar0und per fl oz', '=Comp_Ours_Oz', 0.47, USD, 2), ("Lyre's per fl oz", '=Comp_Lyres_Oz', 0.48, USD, 2),
    ('Ghia per fl oz', '=Comp_Ghia_Oz', 0.51, USD, 2), ('Mingle per fl oz', '=Comp_Mingle_Oz', 0.29, USD, 2),
    ('Rewards back', '=Rewards_Back', 0.05, PCT0, 2),
    ('8-pack per can', "='Prices & margins'!D11", 3.87, USD, 2), ('12-pack per can', "='Prices & margins'!D12", 3.83, USD, 2),
    ('12-pack gross margin', "='Prices & margins'!H12", 0.606, PCT, 3),
]
r = 5
for label, f, site, fmt, dp in CHECKS:
    put(ck, r, [label, f, site, f'=ROUND(B{r},{dp})=ROUND(C{r},{dp})'], fonts={2: GREEN, 3: BLUE})
    ck[f'B{r}'].number_format = fmt; ck[f'C{r}'].number_format = fmt
    r += 1
put(ck, r + 1, ['All checks match?', f'=AND(D5:D{r-1})'], fonts={1: BOLD, 2: BOLD}); ck[f'B{r+1}'].fill = KEYFILL

# Every source code (S1, S2 ...) anywhere in the workbook opens its source.
import re
LINK = {sid: url for sid, *_, url in SOURCES if url.startswith('http')}
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            m = re.match(r'(S\d+)\b', c.value) if isinstance(c.value, str) else None
            if m and m.group(1) in LINK:
                c.hyperlink = LINK[m.group(1)]
                c.font = Font(name=F, color='0563C1', underline='single')

# sheet order
order = ['Read me', 'Inputs', 'Unit cost', 'Fixed costs', 'Prices & margins', 'Grocery waterfall', 'Contribution', 'Break-even', 'Competitors', 'Demand evidence', 'Checks', 'Sources']
wb._sheets = [wb[n] for n in order]
for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False
out = f'{REPO}/docs/Pricing-Strategy-Workbook.xlsx'
wb.calculation.fullCalcOnLoad = True
wb.save(out)
print('saved', out)
