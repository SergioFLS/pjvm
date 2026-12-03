public class Hello {
	public static int add(int a, int b) {
		return a + b;
	}

	static int getFive() {
		return 5;
	}

	public int something() {
		return hashCode();
	}

	public static int fib(int n) {
		if (n == 0 || n == 1) return n;
		return fib(n-1) + fib(n-2);
	}
}
