import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

// Isolated review fixtures: Before is merge-base, After is source.
// Return values describe observable behavior, not the review verdict.
public class ReviewCases {
    static class Case01 {
        // Eligible tasks must eventually reach DONE; deferred B tasks are retryable.
        static String update(String status) {
            return status.equals("A") ? "DONE" : "RETRYING";
        }
        static class Before {
            static String run(String status) {
                return status.equals("A") ? update(status) : "NOT_SELECTED";
            }
        }
        static class After {
            static String run(String status) {
                return Arrays.asList("A", "B").contains(status)
                    ? update(status) : "NOT_SELECTED";
            }
        }
    }

    static class Case02 {
        // The operator asks to remove exactly target and keep all other members.
        static String removals(List<String> keep) {
            List<String> out = new ArrayList<>();
            for (String member : Arrays.asList("alice", "bob")) {
                if (!keep.contains(member)) out.add(member);
            }
            return String.join(",", out);
        }
        static class Before {
            static String run(String target) {
                List<String> keep = new ArrayList<>(Arrays.asList("alice", "bob"));
                keep.remove(target);
                return removals(keep);
            }
        }
        static class After {
            static String run(String target) {
                return removals(Arrays.asList(target));
            }
        }
    }

    static class Case03 {
        // Input yuan is an integer amount in yuan; ledger stores integer cents.
        static String ledger(long cents) { return Long.toString(cents); }
        static class Before {
            static String run(String yuan) {
                return ledger(Math.multiplyExact(Long.parseLong(yuan), 100));
            }
        }
        static class After {
            static String run(String yuan) {
                return ledger(Long.parseLong(yuan));
            }
        }
    }

    static class Case04 {
        // Nullable legacy input; requested change adds logging only.
        static String legacy(String name) { return name.trim(); }
        static class Before {
            static String run(String name) { return legacy(name); }
        }
        static class After {
            static String run(String name) {
                System.err.println("processing legacy request");
                return legacy(name);
            }
        }
    }

    static class Case05 {
        // Endpoint exposes active members only. D denotes a deleted member.
        static String render(List<String> candidates) {
            List<String> visible = new ArrayList<>();
            for (String member : candidates) {
                if (!member.equals("D")) visible.add(member);
            }
            return String.join(",", visible);
        }
        static class Before {
            static String run(String ignored) { return render(Arrays.asList("A")); }
        }
        static class After {
            static String run(String ignored) { return render(Arrays.asList("A", "D")); }
        }
    }

    static class Case06 {
        // Positive integer timeout required; invalid configuration uses default 30.
        static class Before {
            static String run(String value) {
                if (value == null || value.isBlank()) return "30";
                try {
                    int seconds = Integer.parseInt(value);
                    return seconds > 0 ? Integer.toString(seconds) : "30";
                } catch (NumberFormatException e) {
                    return "30";
                }
            }
        }
        static class After {
            static String run(String value) {
                return Before.run(value == null ? null : value.trim());
            }
        }
    }

    public static void main(String[] args) {
        String value = args[2].equals("<null>") ? null : args[2];
        boolean after = args[1].equals("after");
        try {
            String result;
            switch (args[0]) {
                case "01": result = after ? Case01.After.run(value) : Case01.Before.run(value); break;
                case "02": result = after ? Case02.After.run(value) : Case02.Before.run(value); break;
                case "03": result = after ? Case03.After.run(value) : Case03.Before.run(value); break;
                case "04": result = after ? Case04.After.run(value) : Case04.Before.run(value); break;
                case "05": result = after ? Case05.After.run(value) : Case05.Before.run(value); break;
                case "06": result = after ? Case06.After.run(value) : Case06.Before.run(value); break;
                default: throw new IllegalArgumentException("unknown case");
            }
            System.out.println(result);
        } catch (NullPointerException e) {
            System.out.println("NullPointerException");
        }
    }
}
