while true {
  let l = read_line() catch _ { break }
  if trim(l) == "" { continue }
  let n = parse_int(trim(l))?
  var m = n
  var p = 2
  var out = []
  while p * p <= m {
    var e = 0
    while m % p == 0 {
      m = m / p
      e = e + 1
    }
    if e == 1 { out = push(out, str(p)) }
    if e > 1 { out = push(out, "{p}^{e}") }
    p = p + 1
  }
  if m > 1 { out = push(out, str(m)) }
  if len(out) == 0 { out = push(out, "1") }
  let j = join(out, " * ")
  print("{n} = {j}")
}
