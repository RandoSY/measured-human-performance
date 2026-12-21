import com.fairfit.fft.*
import kotlin.math.abs
fun near(a:Double,b:Double) { check(abs(a-b)<1e-8) }
fun main() {
    val a=BccResearch.compare(90.0,72.0,15.0,30.0)!!
    val b=BccResearch.compare(90.0,54.0,15.0,30.0)!!
    near(a.factor,1.0);near(b.factor,0.75);near(b.adjustedW,22.5)
    near(b.baselineSpm,a.baselineSpm);near(b.adjustedSpm,b.baselineSpm*0.75)
    near(BccResearch.compare(90.0,85.0,15.0,30.0)!!.factor,1.0)
    for(bad in listOf(0.0,-1.0,Double.NaN,Double.POSITIVE_INFINITY)){
      check(BccResearch.compare(90.0,bad,15.0,30.0)==null)
      check(BccResearch.compare(90.0,54.0,bad,30.0)==null)
      check(BccResearch.compare(90.0,54.0,15.0,bad)==null)
    }
    check(BccResearch.compare(90.0,91.0,15.0,30.0)==null)
    val c=BccResearch.cases[1]
    near(c.whtr,110.0/175.0)
    check(b.csv(c,15.0,false).contains(",standard\n"))
    check(b.csv(c,15.0,true).trimEnd().lines().all{it.split(",").size==14})
    print(b.csv(c,15.0,true))
}
