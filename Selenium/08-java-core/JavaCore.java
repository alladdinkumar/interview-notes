import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.*;

// @@ core
public class JavaCore {
    record User(String name, int age) {}                    // equals, hashCode and toString included

    static class Key {                                      // equals without hashCode: a defect
        final String id;
        Key(String id) { this.id = id; }
        @Override public boolean equals(Object o) { return o instanceof Key k && k.id.equals(id); }
    }

    interface Browser { default String name() { return "browser"; } }
    static class Chrome implements Browser { @Override public String name() { return "chrome"; } }

    static class Resource implements AutoCloseable {        // the "with" of Java
        final List<String> log;
        Resource(List<String> log) { this.log = log; log.add("open"); }
        @Override public void close() { log.add("close"); }
    }

    static int finallyWins() {
        try { return 1; } finally { System.out.println("finally runs before the return"); }
    }

    public static void main(String[] args) throws InterruptedException {
        String a = "qa", b = "qa", c = new String("qa");
        check(a == b && a != c && a.equals(c));             // the pool, a new object, the value

        Integer small1 = 127, small2 = 127, big1 = 128, big2 = 128;
        check(small1 == small2 && big1 != big2 && big1.equals(big2));

        check(!new HashSet<>(List.of(new Key("1"))).contains(new Key("1")));    // hashCode is missing
        check(new HashSet<>(List.of(new User("asha", 30))).contains(new User("asha", 30)));

        List<User> users = List.of(new User("ravi", 41), new User("asha", 30), new User("mia", 30));
        List<String> names = users.stream().filter(u -> u.age() < 40)
                .sorted(Comparator.comparing(User::age).thenComparing(User::name)).map(User::name).toList();
        check(names.equals(List.of("asha", "mia")));

        Map<Integer, Long> perAge = users.stream()
                .collect(Collectors.groupingBy(User::age, TreeMap::new, Collectors.counting()));
        check(perAge.toString().equals("{30=2, 41=1}"));

        Map<Character, Integer> letters = new LinkedHashMap<>();
        for (char ch : "teest".toCharArray()) letters.merge(ch, 1, Integer::sum);
        check(letters.toString().equals("{t=2, e=2, s=1}"));

        Browser browser = new Chrome();                     // the interface on the left
        check(browser.name().equals("chrome") && finallyWins() == 1);

        List<String> log = new ArrayList<>();
        try (Resource r = new Resource(log)) { log.add("use"); throw new IllegalStateException(); }
        catch (IllegalStateException e) { log.add("catch"); }
        check(log.equals(List.of("open", "use", "close", "catch")));    // closed before the catch

        AtomicInteger count = new AtomicInteger();
        Thread[] threads = new Thread[4];
        for (int i = 0; i < threads.length; i++) {
            threads[i] = Thread.ofVirtual().start(() -> { for (int n = 0; n < 1000; n++) count.incrementAndGet(); });
        }
        for (Thread t : threads) t.join();
        check(count.get() == 4000);
    }

    static void check(boolean ok) { if (!ok) throw new AssertionError(); }
}
// @@ end
