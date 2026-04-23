# Write the benchmarking functions here.
# See "Writing benchmarks" in the asv docs for more information.
from functools import partial


class Comparison:
    """Running time of wrapped empty loops"""
    def __init__(self, length, num_runs=1):
        try:
            from time import process_time
            self.time = process_time
        except ImportError:
            from time import clock
            self.time = clock
        self.iterable = range(int(length))
        self.num_runs = max(1, int(num_runs))

    def run(self, cls):
        pbar = cls(self.iterable)
        t0 = self.time()
        [0 for _ in pbar]  # pylint: disable=pointless-statement
        t1 = self.time()
        return t1 - t0

    def run_statistical(self, cls):
        """Run benchmark multiple times and return statistical summary."""
        from tqdm.utils import compute_stats

        timings = []
        for _ in range(self.num_runs):
            elapsed = self.run(cls)
            timings.append(elapsed)
        return compute_stats(timings)

    def run_by_name(self, method):
        return getattr(self, method.replace("-", "_"))()

    def run_by_name_stats(self, method):
        """Run named benchmark with statistical analysis."""
        fn = getattr(self, method.replace("-", "_"))
        # Extract the cls argument from the bound method and run statistically
        from tqdm.utils import compute_stats

        timings = []
        for _ in range(self.num_runs):
            timings.append(fn())
        return compute_stats(timings)

    def no_progress(self):
        return self.run(lambda x: x)

    def tqdm_optimised(self):
        from tqdm import tqdm
        return self.run(partial(tqdm, miniters=6e5, smoothing=0))

    def tqdm(self):
        from tqdm import tqdm
        return self.run(tqdm)

    def alive_progress(self):
        from alive_progress import alive_bar

        class wrapper:
            def __init__(self, iterable):
                self.iterable = iterable

            def __iter__(self):
                iterable = self.iterable
                with alive_bar(len(iterable)) as bar:
                    for i in iterable:
                        yield i
                        bar()

        return self.run(wrapper)

    # def progressbar(self):
    #     from progressbar.progressbar import ProgressBar
    #     return self.run(ProgressBar())

    def progressbar2(self):
        from progressbar import progressbar
        return self.run(progressbar)

    def rich(self):
        from rich.progress import track
        return self.run(track)


def format_benchmark_result(stats, label=""):
    """
    Format benchmark statistics into a human-readable string using
    tqdm's interval formatting with sub-second precision.

    Parameters
    ----------
    stats  : dict
        Output from compute_stats (mean, std, min, max, median, count).
    label  : str, optional
        Label for the benchmark result.

    Returns
    -------
    str  : Formatted result string.
    """
    from tqdm.std import tqdm

    prefix = f"{label}: " if label else ""
    mean_str = tqdm.format_interval(stats['mean'], precision=3)
    std_str = tqdm.format_interval(stats['std'], precision=3)
    min_str = tqdm.format_interval(stats['min'], precision=3)
    max_str = tqdm.format_interval(stats['max'], precision=3)
    median_str = tqdm.format_interval(stats['median'], precision=3)
    return (
        f"{prefix}mean={mean_str} ±{std_str}"
        f" [min={min_str}, max={max_str}, median={median_str}]"
        f" (n={stats['count']})"
    )


# thorough test against no-progress
slow = Comparison(6e6)


def track_tqdm(method):
    return slow.run_by_name(method)


track_tqdm.params = ["tqdm", "tqdm-optimised", "no-progress"]
track_tqdm.param_names = ["method"]
track_tqdm.unit = "Seconds (lower is better)"

# quick test against alternatives
fast = Comparison(1e5)


def track_alternatives(library):
    return fast.run_by_name(library)


track_alternatives.params = ["rich", "progressbar2", "alive-progress", "tqdm"]
track_alternatives.param_names = ["library"]
track_alternatives.unit = "Seconds (lower is better)"

# statistical benchmarks with multiple runs
slow_stats = Comparison(6e6, num_runs=3)


def track_tqdm_stats(method):
    """Run tqdm benchmarks with statistical analysis."""
    stats = slow_stats.run_by_name_stats(method)
    return stats['mean']


track_tqdm_stats.params = ["tqdm", "tqdm-optimised", "no-progress"]
track_tqdm_stats.param_names = ["method"]
track_tqdm_stats.unit = "Mean seconds (lower is better)"

fast_stats = Comparison(1e5, num_runs=5)


def track_alternatives_stats(library):
    """Run alternative library benchmarks with statistical analysis."""
    stats = fast_stats.run_by_name_stats(library)
    return stats['mean']


track_alternatives_stats.params = ["rich", "progressbar2", "alive-progress", "tqdm"]
track_alternatives_stats.param_names = ["library"]
track_alternatives_stats.unit = "Mean seconds (lower is better)"
