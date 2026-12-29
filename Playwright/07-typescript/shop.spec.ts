// @@ tests
import { test as base, expect, type Locator, type Page } from '@playwright/test';

class ShopPage {
  readonly products: Locator;
  readonly cart: Locator;

  constructor(readonly page: Page) {
    this.products = page.getByRole('listitem');
    this.cart = page.getByTestId('cart-count');
  }

  async add(name: string) {
    const product = this.products.filter({ has: this.page.getByRole('heading', { name, exact: true }) });
    await product.getByRole('button', { name: 'Add to cart' }).click();
  }
}

const test = base.extend<{ shop: ShopPage }>({
  shop: async ({ page }, use) => {                              // set-up
    const answer = await page.request.post('/api/login', { data: { email: 'asha@example.com', password: 'secret' } });
    expect(answer.ok()).toBeTruthy();
    await page.goto('/products');
    await use(new ShopPage(page));                              // the test runs here, cleanup would follow
  },
});

test('buy two products @smoke', async ({ shop }) => {
  await test.step('fill the cart', async () => {
    await shop.add('Pen');
    await shop.add('Bag');
  });
  await expect(shop.cart).toHaveText('2');
});

test('empty shop', async ({ shop, page }) => {
  await page.route('**/api/products*', route => route.fulfill({ json: [] }));
  await page.reload();
  await expect(shop.products).toHaveCount(0);
});

for (const [email, password] of [['asha@example.com', 'wrong'], ['nobody@example.com', 'secret']]) {
  test(`login refused for ${email} / ${password}`, async ({ page }) => {
    await page.goto('/');
    await page.getByLabel('Email').fill(email);
    await page.getByLabel('Password').fill(password);
    await page.getByRole('button', { name: 'Log in' }).click();
    await expect(page.getByRole('alert')).toHaveText('Wrong email or password');
  });
}
// @@ end
